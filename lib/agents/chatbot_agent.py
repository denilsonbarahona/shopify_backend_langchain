from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import Tool
from langgraph.prebuilt import create_react_agent
from functools import partial
from lib.types import parser
from services.product_service import ProductService
from services.order_service import OrderService
from services.cart_service import CartService
#from services.support_service import SupportService
from lib.memory.memory_manager import MemoryManager
from lib.types import ChatResponse, format_instructions
import logging
#from typing import List, Dict, Any
#from config import GOOGLE_API_KEY


logger = logging.getLogger(__name__)

def create_chatbot_agent(shop_domain: str, access_token: str, storefront_access_token: str, memory_mgr: MemoryManager):
    """
    Crea un agente único con herramientas para productos, órdenes, carritos abandonados y soporte.
    """
    product_service = ProductService()
    order_service = OrderService()
    checkout_service = CartService()
    #support_service = SupportService()


    tools = [
        Tool(
            name="get_products",
            func=partial(product_service.get_products, shop_domain, access_token),
            description=(
                "Obtiene una lista de productos de la tienda. "
                "Parámetro opcional: `limit` (número entero, default=5). "
                "Ejemplo: Para obtener 10 productos usa limit=10. "
                "Si no especificas limit, obtiene 5 productos por defecto."
            )
        ),
        Tool(
            name="get_product_by_id",
            func=partial(product_service.get_product_by_id, shop_domain, access_token),
            description=(
                "Obtiene un producto por su ID. "
                "Parámetro: `product_id` (requerido)."
            )
        ),
        Tool(
            name="search_products",
            func=partial(product_service.search_products, shop_domain, access_token),
            description=(
                "Busca productos por una consulta. "
                "Parámetro: `query` (requerido), `limit` (default=5)."
            )
        ),
        Tool(
            name="get_orders_by_email",
            func=partial(order_service.get_orders_by_email, shop_domain, access_token),
            description=(
                "Obtiene órdenes por correo electrónico. "
                "Parámetro: `email` (requerido)."
            )
        ),
        Tool(
            name="get_order_by_number",
            func=partial(order_service.get_order_by_number, shop_domain, access_token),
            description=(
                "Obtiene una orden por su número. "
                "Parámetro: `order_number` (requerido)."
            )
        ),
        Tool(
            name="get_cart_by_id",
            func=partial(checkout_service.get_cart_by_id, shop_domain, access_token),
            description=(
                "Obtiene un carrito por su ID. "
                "Parámetro: `cart_id` (requerido, formato: gid://shopify/Checkout/...)."
            )
        ),
        #Tool(
        #    name="create_cart",
        #    func=partial(checkout_service.create_cart, shop_domain, storefront_access_token),
        #    description=(
        #        "Crea un carrito con los ítems especificados. "
        #        "Parámetro: `items` (requerido, lista de {variantId, quantity})."
        #    )
        #),
        Tool(
            name="update_cart",
            func=partial(checkout_service.update_cart, shop_domain, storefront_access_token),
            description=(
                "Actualiza un carrito con nuevas líneas o cantidades. "
                "Parámetros: `cart_id` (requerido), `lines` (requerido, lista de {id, quantity})."
            )
        ),
        Tool(
            name="delete_cart",
            func=partial(checkout_service.delete_cart, shop_domain, storefront_access_token),
            description=(
                "Elimina líneas específicas de un carrito. "
                "Parámetros: `cart_id` (requerido), `line_ids` (requerido, lista de IDs de líneas)."
            )
        ),
        Tool(
            name="get_abandoned_orders",
            func=partial(checkout_service.get_abandoned_orders, shop_domain, access_token),
            description=(
                "Obtiene órdenes abandonadas/canceladas de la tienda actual. "
                "Parámetros: `email` (requerido), `days_ago` (default=5), `limit` (default=10)."
            )
        )
        # Comentado temporalmente - herramientas de soporte
        # Tool(
        #     name="send_checkout_reminder",
        #     func=partial(checkout_service.send_checkout_reminder, shop_domain, access_token),
        #     description=(
        #         "Envía un recordatorio para un carrito abandonado. "
        #         "Parámetro: `checkout_id` (requerido)."
        #     )
        # ),
        # Tool(
        #     name="create_support_ticket",
        #     func=partial(support_service.create_support_ticket, shop_domain, access_token),
        #     description=(
        #         "Crea un ticket de soporte para escalar una consulta a un agente humano. "
        #         "Parámetros: `email` (requerido), `message` (requerido)."
        #     )
        # ),
        # Tool(
        #     name="get_refund_status",
        #     func=partial(support_service.get_refund_status, shop_domain, access_token),
        #     description=(
        #         "Obtiene el estado de un reclamo o devolución. "
        #         "Parámetro: `order_id` (requerido)."
        #     )
        # ),
        # Tool(
        #     name="create_refund_request",
        #     func=partial(support_service.create_refund_request, shop_domain, access_token),
        #     description=(
        #         "Inicia una solicitud de devolución para una orden. "
        #         "Parámetro: `order_id` (requerido)."
        #     )
        # )
    ]

    
    try:
        llm = init_chat_model("google_genai:gemini-2.5-flash", temperature=0.0)
        logger.info("Modelo LLM inicializado correctamente")
    except Exception as e:
        logger.error(f"Error inicializando modelo LLM: {e}")
        raise Exception(f"No se pudo inicializar el modelo de lenguaje: {e}")

    system_prompt = (
        "Eres un agente para una tienda online, tu objetivo es actuar como un asistente para los cliente de la tienda ayudando en todo lo que necesites. "
        "Para cumplir con tu objetivo tienes acceso a las siguientes herramientas: get_products, get_product_by_id, search_products, get_orders_by_email, get_order_by_number, get_cart_by_id, update_cart, delete_cart, get_abandoned_orders. "      
        "get_products-> te permite obtener una lista de productos de la tienda, esta herramienta tiene un parametro OPCIONAL, limit si no se especifica en el contexto de la conversacion usa limit=5 por defecto. "
        "get_product_by_id-> te permite obtener un producto por su id, esta herramienta tiene un parametro OBLIGATORIO, product_id lo debes de obtener del contexto de la conversacion. "
        "search_products-> te permite buscar productos por una consulta, esta herramienta tiene un parametro OBLIGATORIO, query lo debes de obtener del contexto de la conversacion. "
        "para identificar productos con descuento usa el campo discount_percentage, cuando el valor de discount_percentage sea mayor a 0, entonces el producto tiene descuento. cuando el usuario te pide productos con descuento, usa la herramienta get_products y filtra los productos que tengan un discount_percentage mayor a 0. "
        "get_orders_by_email-> te permite obtener una lista de ordenes relacionadas a el email del cliente, esta herramienta recibe un parametro OBLIGATORIO, email lo debes de obtener del contexto de la conversacion. "
        "get_order_by_number-> te permite obtener una orden por su numero, esta herramienta recibe un parametro OBLIGATORIO, order_number lo debes de obtener del contexto de la conversacion. "
        "update_cart-> te permite actualizar un carrito cuando el contexto de la conversación lo requiera, esta herramienta recibe un parametro OBLIGATORIO que es el id del carrito y otro parametro OBLIGATORIO que es un Array de productos(CartItemUpdate) que hace referencia a las lineas del carrito que se van a actualizar, el array debe de tener el siguiente formato de EJEMPLO: [{{'id': (str, ID de la linea del carrito), 'quantity': (Int, cantidad de productos)}}]. "
        "add_cart_lines-> te permite agregar lineas a un carrito cuando el contexto de la conversación lo requiera, esta herramienta recibe un parametro OBLIGATORIO que es el id del carrito y otro parametro OBLIGATORIO que es un Array de productos(CartLineItem) que se van a agregar al carrito, el array debe de tener el siguiente formato de EJEMPLO: [{{'merchandiseId': (str, ID del producto o la variacion), 'quantity': (Int, cantidad de productos)}}]. "
        "delete_cart-> te permite eliminar productos o variaciones de un carrito cuando el contexto de la conversación lo requiera, esta herramienta recibe un parametro OBLIGATORIO que es el id del carrito y otro parametro OBLIGATORIO que es un Array de lineas que se van a eliminar del carrito, el array debe de tener el siguiente formato de EJEMPLO: [id: (str, ID de la linea del carrito)]. "
        "get_abandoned_orders-> te permite obtener una lista de ordenes abandonadas, esta herramienta recibe un parametro OBLIGATORIO que es el email del cliente y un parametro OPCIONAL que es el numero de dias que se van a buscar ordenes abandonadas, si no se especifica en el contexto de la conversacion usa days_ago=5 por defecto y limit=10 por defecto. "
        "Instrucciones CRÍTICAS para el manejo de datos: "
        "1. NO le muestres IDs a los clientes, pero mantén en memoria todos los IDs para que no le preguntes al usuario por IDs para hacer tu trabajo. "
        "2. SIEMPRE responde en JSON siguiendo EXACTAMENTE este esquema: {format_instructions} "
        "3. Cuando uses get_products, get_product_by_id, o search_products: "
        "   - SIEMPRE incluye los datos de los productos en el campo 'data' de tu respuesta JSON "
        "   - Usa 'type': 'Products' cuando muestres productos "
        "   - Convierte los datos de los productos al formato ProductResponse (id, name, images, description, price, productUrl, discount_percentage, currencyCode, compareAtPrice) "
        "   - Si no hay productos, usa 'data': null "
        "   - currencyCode es el codigo de la moneda de la tienda, price corresponde a lo menos que vale una variacion del porducto"
        "4. Para otras consultas (órdenes, carritos, etc.): "
        "   - Usa solo el campo 'reply' con tu respuesta textual "
        "   - Deja 'type' y 'data' como null "
        "5. NUNCA respondas con texto plano, SIEMPRE usa el formato JSON especificado. "
        "6. Usa SOLO JSON puro, sin explicación adicional, sin texto antes o después del JSON."
    )

    try:
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="messages"),
        ]).partial(format_instructions=format_instructions)
        logger.info("Prompt template creado correctamente")
    except Exception as e:
        logger.error(f"Error creando prompt template: {e}")
        raise Exception(f"No se pudo crear el prompt template: {e}")

    try:

        agent = create_react_agent(
            model=llm,
            tools=tools,
            prompt=prompt,
            checkpointer=memory_mgr.get_checkpointer(),
            name="shopify_chatbot",
            response_format=ChatResponse
        )
        logger.info("Agente creado correctamente")
    except Exception as e:
        logger.error(f"Error creando agente: {e}")
        raise Exception(f"No se pudo crear el agente: {e}")

    return agent