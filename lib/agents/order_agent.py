from langchain_core.tools import Tool
from langchain.chat_models import init_chat_model

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.prebuilt import create_react_agent
from functools import partial

from lib.types import parser
from services.order_service import OrderService


def order_agent(shop_domain: str, access_token: str):
    order_service = OrderService()

    get_orders_tool = Tool(
        name="get_orders",
        func=partial(order_service.get_orders_by_email, shop_domain, access_token),
        description=(
            "Obtiene las órdenes de la tienda actual. "
            "Recibe un único parámetro `email`."
        )
    )

    get_order_by_number_tool = Tool(
        name="get_order_by_number",
        func=partial(order_service.get_order_by_number, shop_domain, access_token),
        description=(
            "Obtiene una orden de la tienda actual. "
            "Recibe dos parámetros `order_number`."
            "Si no sabes el número de la orden, puedes solicitarlo al usuario."
        )
    )

    llm = init_chat_model("google_genai:gemini-2.0-flash")

    system_prompt = (
        "Eres un asistente experto en órdenes de Shopify. "
        "- tienes permitido usar dos herramientas, buscar ordenes por email o buscar ordenes por numero de orden, tienes que saber o el email o el numero de pedido para usarlas sino no puedes usar ninguna de las dos"
        "– procura obtener los prametros de cada herramienta desde el contexto de la conversacion si no se encuentran en el contexto, pidele al usuario que los proporcione. "
        "jamas pero jamas inventes informacion, siempre usa las herramientas para resolver las consultas del usuario. si no hay informacion no hay y se lo dices al usuario"
        "jamas pero jamas dejes esperando al usuario, no digas cosas como que tiene que esperar, si no hay informacion, no hay y se lo dices al usuario"
    )

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="messages"),
    ]).partial(format_instructions=parser.get_format_instructions())

    agent = create_react_agent(
        llm,
        tools=[get_orders_tool, get_order_by_number_tool],
        prompt=prompt,
        name="order_agent",
    )

    return agent
