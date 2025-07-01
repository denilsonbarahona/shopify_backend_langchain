from fastapi import FastAPI, HTTPException, Depends, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import shopify
from datetime import datetime
from fastapi.responses import RedirectResponse

from langchain_core.messages import HumanMessage
import config
from database import get_db, Shop
from lib import verify_hmac
from lib.types import ChatRequest
from lib.agent import OrchestratorAgent
from lib.memory.memory_manager import MemoryManager
from services.cart_service import CartService

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root(request: Request, shop: str = Query(None), hmac: str = Query(None), timestamp: str = Query(None), host: str = Query(None)):
    if shop and hmac:
        params = dict(request.query_params)
        if not verify_hmac(params.copy(), config.SHOPIFY_API_SECRET or ""):
            raise HTTPException(400, "Invalid HMAC signature")
        return RedirectResponse(f"/install?shop={shop}")
    return {"message": "Bienvenido al Chatbot de Shopify"}


@app.get("/install")
async def install(shop: str):
    try:
        session = shopify.Session(shop, config.SHOPIFY_API_VERSION)
        auth_url = session.create_permission_url(
            config.SHOPIFY_SCOPES,
            config.REDIRECT_URI
        )
        return RedirectResponse(url=auth_url)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/auth/callback")
async def auth_callback(request: Request, db: Session = Depends(get_db)):
    try:
        params = dict(request.query_params)  
        session = shopify.Session(params["shop"], config.SHOPIFY_API_VERSION)
        access_token = session.request_token(params)
        
        shop_record = db.query(Shop).filter(Shop.shop_domain == params["shop"]).first()
        if shop_record:
            db.query(Shop).filter(Shop.shop_domain == params["shop"]).update({
                Shop.access_token: access_token,
                Shop.is_active: True,
                Shop.installed_at: datetime.utcnow()
            })
        else:
            shop_record = Shop(
                shop_domain=params["shop"],
                access_token=access_token,
                installed_at=datetime.utcnow()
            )
            db.add(shop_record)
        
        db.commit()
        
        return {"message": "App instalada exitosamente", "shop": params["shop"], "access_token": access_token}
    except Exception as e:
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

    memory_mgr = MemoryManager(redis_url="redis://localhost:6379")
    orchestrator = OrchestratorAgent(shop, token, memory_mgr)
    try:
        thread_id = request.thread_id or f"{shop}_{request.session_id}"
        messages = [HumanMessage(content=request.message)]
        result = await orchestrator.ainvoke(
            {"messages": messages},
            thread_id=thread_id
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {e}")

@app.post("/api/test")
async def test_endpoint(
    shop: str,
    request: ChatRequest,
    db: Session = Depends(get_db)):
    cart_service = CartService()
    shop_record = db.query(Shop).filter(Shop.shop_domain == shop, Shop.is_active == True).first()
    if not shop_record:
        raise HTTPException(status_code=401, detail="Shop no activa")
    token = str(shop_record.access_token)
    cart = cart_service.get_cart_by_id(shop,token,1)
    return cart