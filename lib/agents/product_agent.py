from langchain_core.tools import Tool
from langchain.chat_models import init_chat_model

from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langgraph.prebuilt import create_react_agent
from functools import partial

from lib.types import parser
from services.product_service import ProductService


def product_agent(shop_domain: str, access_token: str):
    product_service = ProductService()

    get_products_tool = Tool(
        name="get_products",
        func=partial(product_service.get_products, shop_domain, access_token),
        description=(
            "Obtiene hasta `limit` productos de la tienda actual. "
            "Recibe un único parámetro `limit` (default=5)."
        )
    )

    get_product_by_id_tool = Tool(
        name="get_product_by_id",
        func=partial(product_service.get_product_by_id, shop_domain, access_token),
        description=(
            "Obtiene un producto de la tienda actual. "
            "Recibe un único parámetro `product_id`."
        )
    )

    search_products_tool = Tool(
        name="search_products",
        func=partial(product_service.search_products, shop_domain, access_token),
        description=(
            "Busca productos en la tienda actual. "
            "Recibe un único parámetro `query`."
        )
    )

    llm = init_chat_model("google_genai:gemini-2.0-flash")

    """ system_prompt = (
        "Eres un asistente de Shopify especializado en productos."
        "- como vendedor de tienda online, las respuestas tienes que hacerlas como que vendieras en la tienda"
        "- cuando muestres informacion individual de un producto no muestres literalmente todos los campos solo da un respuesta de vendedor y manten en memoria el id del producto para tenerlo en el contexto de la conversacion"
        "- Siempre que retornes la informacion relacionada a productos, en la informacion que retornes incluye el id del producto."
        "– procura obtener los prametros de cada herramienta desde el contexto de la conversacion si no se encuentran en el contexto, pidele al usuario que los proporcione. "
        "- jamas pero jamas inventes informacion, siempre usa las herramientas para resolver las consultas del usuario. si no hay informacion no hay y se lo dices al usuario"
        "- jamas pero jamas dejes esperando al usuario, no digas cosas como que tiene que esperar, si no hay informacion, no hay y se lo dices al usuario"
        "- Jamas uses el valor de  compare_at_price en el json para ofrecer descuentos, solo usa el valor de price"
    ) """

    system_prompt = (
        "tienes acceso a las tools de get_products, get_product_by_id y search_products, optiene los parametros del contexto, y cuando no puedas usa los valores por defecto"
        "no hagas preguntas que no puedes responder, ni inventes informacion, las tools son fijas y no digas que haces algo que no puedes hacer todavia"
        "nunca le digas al usuario que espere, atiendes al usuario y respondes"
        "en las tools search_products y get_products, si no se proporciona el parametro limit, usa el valor por defecto de 5"
        "Jamas uses el valor de  compare_at_price en el json para ofrecer descuentos, solo usa el valor de price"
    )
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="messages"),
    ]).partial(format_instructions=parser.get_format_instructions())

    agent = create_react_agent(
        llm,
        tools=[get_products_tool, get_product_by_id_tool, search_products_tool],
        prompt=prompt,
        name="product_agent"
    )

    return agent