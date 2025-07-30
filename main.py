from fastapi import FastAPI, HTTPException, Depends, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import datetime
import logging
from fastapi.responses import RedirectResponse
from typing import Optional, List, Dict, Any

from config import SHOPIFY_API_KEY, SHOPIFY_API_SECRET, SHOPIFY_SCOPES, REDIRECT_URI
from database import get_db, Shop
from lib import verify_hmac
from lib.types import ChatRequest, CartLineItem
from lib.agents.chatbot_agent import create_chatbot_agent
from lib.memory.memory_manager import MemoryManager
from services.order_service import OrderService
from services.product_service import ProductService
from services.cart_service import CartService
from lib.graphql.shopify_graphql import make_rest_request

from langchain_core.messages import HumanMessage
from pydantic import BaseModel
from services.chat_history_service import ChatHistoryService
from lib.validators import validate_chat_history_params, validate_shop_active
from lib.types import ChatHistoryRequest, ChatHistoryResponse, parser
from langchain_core.output_parsers import PydanticOutputParser

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logger = logging.getLogger(__name__)

OAUTH_AUTHORIZE_URL = "/admin/oauth/authorize"
OAUTH_TOKEN_URL = "/admin/oauth/access_token"

@app.get("/")
async def root(request: Request, shop: str = Query(None), hmac: str = Query(None)):
    if shop and hmac:
        params = dict(request.query_params)
        if not verify_hmac(params.copy(), SHOPIFY_API_SECRET or ""):
            logger.error("Firma HMAC inválida")
            raise HTTPException(status_code=400, detail="Firma HMAC inválida")
        return RedirectResponse(f"/install?shop={shop}")
    return {"mensaje": "Bienvenido al Chatbot de Shopify"}

@app.get("/install")
async def install(shop: str):
    try:
        auth_url = (
            f"https://{shop}{OAUTH_AUTHORIZE_URL}"
            f"?client_id={SHOPIFY_API_KEY}"
            f"&scope={','.join(SHOPIFY_SCOPES)}"
            f"&redirect_uri={REDIRECT_URI}"
        )
        logger.info(f"Generando URL de autorización para {shop}")
        return RedirectResponse(url=auth_url)
    except Exception as e:
        logger.error(f"Error al generar URL de autorización: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/auth/callback")
async def auth_callback(request: Request, db: Session = Depends(get_db)):
    try:
        params = dict(request.query_params)
        shop_domain = params.get("shop")
        code = params.get("code")
        
        if not shop_domain or not code:
            logger.error("Faltan parámetros shop o code")
            raise HTTPException(status_code=400, detail="Faltan parámetros shop o code")

        payload = {
            "client_id": SHOPIFY_API_KEY,
            "client_secret": SHOPIFY_API_SECRET,
            "code": code
        }
        response_data = make_rest_request(
            shop_domain=shop_domain,
            endpoint=OAUTH_TOKEN_URL,
            method="POST",
            payload=payload
        )
        if not response_data or "access_token" not in response_data:
            logger.error(f"Respuesta inválida o sin access_token: {response_data}")
            raise HTTPException(status_code=400, detail="No se pudo obtener el token de acceso")

        access_token = response_data["access_token"]

        storefront_payload = {
            "storefront_access_token": {
                "title": "Chatbot Storefront Token"
            }
        }
        storefront_response = make_rest_request(
            shop_domain=shop_domain,
            endpoint=f"storefront_access_tokens.json",
            method="POST",
            access_token=access_token,
            payload=storefront_payload
        )
        
        storefront_access_token = storefront_response.get("storefront_access_token", {}).get("access_token", None)
        if not storefront_access_token:
            logger.error(f"No se pudo crear el Storefront Access Token: {storefront_response}")
            raise HTTPException(status_code=400, detail="No se pudo crear el Storefront Access Token")

        shop_data = {
            "shop_domain": shop_domain,
            "access_token": access_token,
            "is_active": True,
            "storefront_access_token": storefront_access_token,
            "installed_at": datetime.now()
        }
        shop_record = Shop(**shop_data)
        db.merge(shop_record)
        db.commit()
        
        logger.info(f"Aplicación instalada exitosamente para {shop_domain}")
        return {"mensaje": "Aplicación instalada exitosamente", "tienda": shop_domain}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error en callback de autenticación: {e}, Respuesta: {response_data if 'response_data' in locals() else 'No disponible'}")
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/api/chat")
async def chat_endpoint(
    shop: str,
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    shop_record = db.query(Shop).filter(Shop.shop_domain == shop, Shop.is_active == True).first()
    if not shop_record:
        raise HTTPException(status_code=401, detail="Shop no activa")
    token = str(shop_record.access_token)
    storefront_token = str(shop_record.storefront_access_token)
    memory_mgr = MemoryManager(redis_url="redis://localhost:6379")
   
    agent = create_chatbot_agent(
            shop_domain=shop,
            access_token=token,
            storefront_access_token=storefront_token,
            memory_mgr=memory_mgr
        )
    try:   
        thread_id = request.thread_id or f"{shop}_{request.session_id}"
        messages = [{"role": "user", "content": request.message}]
        
        result = agent.invoke(
                {"messages": messages},
                config={"configurable": {"thread_id": thread_id}}
         )
        """ raw = result["messages"][-1].content
        output: ChatResponse = parser.parse(raw) """
        #ai_messages = [msg for msg in result.get("messages", []) if msg.type == "ai"]
        #last_ai_message = ai_messages[-1]
        #print(last_ai_message, 'ai_messages')
        #parsed_response = parser.parse(last_ai_message.content)
        #return parsed_response.dict()
        # print(result["structured_response"], 'result')
        return result["structured_response"]
    except Exception as e:
        logger.error(f"Error en chat_endpoint para {shop}: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error interno del servidor: {str(e)}")

@app.post("/api/test")
async def test_endpoint(
    shop: str,
    request: ChatRequest,
    db: Session = Depends(get_db)):
    order_service = OrderService()
    product_service = ProductService()
    cart_service = CartService()
    shop_record = db.query(Shop).filter(Shop.shop_domain == shop, Shop.is_active == True).first()
    if not shop_record:
        raise HTTPException(status_code=401, detail="Shop no activa")
    token = str(shop_record.access_token)
    storefront_token = str(shop_record.storefront_access_token)
    # orders = order_service.get_order_by_number(shop, token, 1002)
    # products = product_service.search_products(shop, token, "shirt")
    
    # Ejemplo: Aumentar la cantidad de un producto existente en el carrito
    existing_cart_id = "gid://shopify/Cart/hWN0MzqaAGYv2Ane0RvZJN1m?key=26b9d9a53f271941b65721dfe2caeb7a"
    
    # Actualizar la cantidad del producto existente (ID de la línea del carrito)
    updated_line = {
        "id": "gid://shopify/CartLine/ead01946-9f6e-4582-9885-76a9a0e0ea2a?cart=hWN0MzqaAGYv2Ane0RvZJN1m",
        "quantity": 3  # Cambiar de 1 a 3
    }

    create_cart_items: list[CartLineItem] = [{'merchandiseId': 'gid://shopify/ProductVariant/42257532256353', 'quantity': 2}]
    
    # Actualizar el carrito existente
    #updated_cart = cart_service.update_cart(shop, storefront_token, existing_cart_id, [updated_line])
    
    # Ejemplo comentado: Agregar un nuevo item al carrito existente
    # new_item = {
    #     "merchandiseId": "gid://shopify/ProductVariant/42257532289121",  # Variante "L"
    #     "quantity": 2
    # }
    # updated_cart = cart_service.add_cart_lines(shop, storefront_token, existing_cart_id, [new_item])
    
    # return cart_service.get_abandoned_orders(shop, token, "91sbarahona@gmail.com")
    # return product_service.get_products(shop, token)
    # return cart_service.create_cart(shop, storefront_token, create_cart_items, None)
    return order_service.get_order_by_number(shop, token, 1002)

@app.get("/api/chat/history", response_model=ChatHistoryResponse)
async def get_chat_history(
    shop: str,
    thread_id: Optional[str] = None,
    session_id: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Recupera el historial de chat desde Redis."""
    print("get_chat_history")
    try:

        # Construir thread_id si es necesario
        final_thread_id = thread_id or f"{shop}_{session_id}"
        
        # Validar tienda
        shop_record = db.query(Shop).filter(
            Shop.shop_domain == shop, 
            Shop.is_active == True
        ).first()
        validate_shop_active(shop_record)
        
        # Recuperar historial
        chat_service = ChatHistoryService()
        return chat_service.get_chat_history(final_thread_id)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error en get_chat_history para {shop}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500, 
            detail=f"Error interno del servidor: {str(e)}"
        )


    
    