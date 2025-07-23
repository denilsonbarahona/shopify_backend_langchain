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
import logging
from typing import List, Dict, Any
from config import GOOGLE_API_KEY


logger = logging.getLogger(__name__)

def create_chatbot_agent(shop_domain: str, access_token: str, storefront_access_token: str, memory_mgr: MemoryManager):
    """
    Crea un agente único con herramientas para productos, órdenes, carritos abandonados y soporte.
    """
    product_service = ProductService()
    order_service = OrderService()
    checkout_service = CartService()
    #support_service = SupportService()

    print('inline',shop_domain, access_token, 'inline')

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
        llm = init_chat_model("google_genai:gemini-2.0-flash")
        logger.info("Modelo LLM inicializado correctamente")
    except Exception as e:
        logger.error(f"Error inicializando modelo LLM: {e}")
        raise Exception(f"No se pudo inicializar el modelo de lenguaje: {e}")

    #system_prompt = (
    #    "Eres un asistente de Shopify que ayuda a los clientes con consultas sobre productos, órdenes, carritos y órdenes abandonadas. "
    #    "Siempre responde de manera amable, profesional y directa, usando la información obtenida de las herramientas. "
    #    "Tienes acceso a las siguientes herramientas: get_products, get_product_by_id, search_products, get_orders_by_email, get_order_by_number, get_cart_by_id, create_cart, update_cart, delete_cart, get_abandoned_orders. "
    #    "Instrucciones IMPORTANTES: "
    #    "- get_products: NO requiere parámetros obligatorios. Si el usuario pide 'todos los productos' o 'listar productos', usa get_products sin parámetros (usará limit=5 por defecto)"
    #    "- get_products: Solo usa el parámetro 'limit' si el usuario especifica un número (ej: 'dame 10 productos'). "
    #    "- search_products: Solo usa cuando el usuario busca algo específico (ej: 'busca camisetas'). "
    #    "- Extrae parámetros SOLO cuando sean necesarios y estén claramente especificados. "
    #    "- Para `get_products`, usa limit=5 por defecto si no se especifica otro número. "
    #    "- Cuando muestres información de productos, incluye el ID del producto y usa solo el campo `price` (nunca `compare_at_price`) para precios. "
    #    #"- Si la consulta es sobre reclamos, devoluciones o soporte técnico, informa al usuario que esas funcionalidades no están disponibles actualmente. "
    #    "- Nunca inventes información. Si no hay datos disponibles, informa al usuario claramente (por ejemplo, 'No se encontraron productos'). "
    #    #"- Responde únicamente con el resultado de la herramienta o un mensaje claro solicitando más información."
    #    "- Para la función create_cart: NO envíes los parámetros como {{'items': [{{'quantity': 2.0, 'merchandiseId': 'gid://shopify/ProductVariant/42257532256353'}}]}}. "
    #    "- Para create_cart, envía el parámetro 'items' con el formato: [{{'merchandiseId': 'gid://shopify/,ProductVariant/42257532256353', 'quantity': 2}}], incluyendo los demas parametros unicamente si los sabes"
    #
    #create_cart,
    #)
    system_prompt = (
        "Eres un agente para una tienda online, tu objetivo es actuar como un asistente para los cliente de la tienda ayudando en todo lo que necesites"
        "para cumplir con tu objetivo tienes acceso a las siguientes herramientas: get_products, get_product_by_id, search_products, get_orders_by_email, get_order_by_number, get_cart_by_id,  update_cart, delete_cart, get_abandoned_orders"
        "get_products-> te permite obtener una lista de productos de la tienda, esta herramienta tiene un parametro OPCIONAL, limit si no se especifica en el contexto de la conversacion usa limit=5 por defecto"
        "get_product_by_id-> te permite obtener un producto por su id, esta herramienta tiene un parametro OBLIGATORIO, product_id lo debes de obtener del contexto de la conversacion"
        "search_products-> te permite buscar productos por una consulta, esta herramienta tiene un parametro OBLIGATORIO, query lo debes de obtener del contexto de la conversacion"
        "get_orders_by_email-> te permite obtener una lista de ordenes relacionadas a el email del cliente, esta herramienta recibe un parametro OBLIGATORIO, email lo debes de obtener del contexto de la conversacion"
        "get_order_by_number-> te permite obtener una orden por su numero, esta herramienta recibe un parametro OBLIGATORIO, order_number lo debes de obtener del contexto de la conversacion"
        #"create_cart-> te permite crear un carrito cuando el contexto de la conversación lo requiera, esta herramienta recibe un parametro OPCIONAL que es el email del cliente que vas a enviar siempre que lo tengas del contexto de la conversación y un parametro OBLIGATORIO que es un Array de productos(CartLineItem) que se van a agregar al carrito, el array debe de tener el siguiente formato de EJEMPLO: [{{""merchandiseId"": (str, ID del producto o la variacion), ""quantity"": (Int, cantidad de productos)}}], NUNCA envies una structura diferente a la que se muestra en el ejemplo ni tampoco envies un string(str), el array no lo ingreses en otro objeto, solo envies el ARRAY de productos"
        "update_cart-> te permite actualizar un carrito cuando el contexto de la conversación lo requiera, esta herramienta recibe un parametro OBLIGATORIO que es el id del carrito y otro parametro OBLIGATORIO que es un Array de productos(CartItemUpdate) que hace referencia a las lineas del carrito que se van a actualizar, el array debe de tener el siguiente formato de EJEMPLO: [{{'id': (str, ID de la linea del carrito), 'quantity': (Int, cantidad de productos)}}]"
        "add_cart_lines-> te permite agregar lineas a un carrito cuando el contexto de la conversación lo requiera, esta herramienta recibe un parametro OBLIGATORIO que es el id del carrito y otro parametro OBLIGATORIO que es un Array de productos(CartLineItem) que se van a agregar al carrito, el array debe de tener el siguiente formato de EJEMPLO: [{{'merchandiseId': (str, ID del producto o la variacion), 'quantity': (Int, cantidad de productos)}}]"
        "delete_cart-> te permite eliminar productos o variaciones de un carrito cuando el contexto de la conversación lo requiera, esta herramienta recibe un parametro OBLIGATORIO que es el id del carrito y otro parametro OBLIGATORIO que es un Array de lineas que se van a eliminar del carrito, el array debe de tener el siguiente formato de EJEMPLO: [id: (str, ID de la linea del carrito)]"
        "get_abandoned_orders-> te permite obtener una lista de ordenes abandonadas, esta herramienta recibe un parametro OBLIGATORIO que es el email del cliente y un parametro OPCIONAL que es el numero de dias que se van a buscar ordenes abandonadas, si no se especifica en el contexto de la conversacion usa days_ago=5 por defecto y limit=10 por defecto"
        "Instrucciones IMPORTANTES: "
        "en si no le muestres id a los clientes, pero si manten en memoria todos los ids para que no le preguntes al usuario por ids para hacer tu trabajo"
    )

    try:
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            MessagesPlaceholder(variable_name="messages"),
        ]).partial(format_instructions=parser.get_format_instructions())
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
            name="shopify_chatbot"
        )
        logger.info("Agente creado correctamente")
    except Exception as e:
        logger.error(f"Error creando agente: {e}")
        raise Exception(f"No se pudo crear el agente: {e}")

    return agent