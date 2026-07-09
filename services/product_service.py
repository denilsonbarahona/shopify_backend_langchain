from typing import List, Dict, Any
from lib.graphql.shopify_graphql import make_graphql_request
from lib.graphql.queries.product_queries import PRODUCT_FIELDS_FRAGMENT, GET_PRODUCTS_QUERY, GET_PRODUCT_BY_ID_QUERY, SEARCH_PRODUCTS_QUERY
from lib.utils import add_extra_product_info


class ProductService:
    def __init__(self):
        pass

    def get_products(self, shop_domain: str, access_token: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Obtiene una lista de productos con un límite especificado.
        """
        # Maneja el caso donde limit es un diccionario vacío o None
        actual_limit = limit if isinstance(limit, int) and limit > 0 else 5
        print(f"Obteniendo productos con límite: {actual_limit}")
        print(shop_domain, access_token, 'shop_domain, access_token')
        query = f"{PRODUCT_FIELDS_FRAGMENT}\n{GET_PRODUCTS_QUERY}"
        variables = {"limit": actual_limit}
        response_data = make_graphql_request(shop_domain, access_token, query, variables)
        products = response_data.get("products", {}).get("edges", [])
        return [add_extra_product_info(edge["node"]) for edge in products]

    def get_product_by_id(self, shop_domain: str, access_token: str, product_id: int) -> Dict[str, Any]:
        """
        Obtiene un producto específico por su ID.
        """
        query = f"{PRODUCT_FIELDS_FRAGMENT}\n{GET_PRODUCT_BY_ID_QUERY}"
        variables = {"id": f"gid://shopify/Product/{product_id}"}
        response_data = make_graphql_request(shop_domain, access_token, query, variables)
        product = response_data.get("product", {})
        return add_extra_product_info(product) if product else {}

    def search_products(self, shop_domain: str, access_token: str, query: str, limit: int = 5) -> List[Dict[str, Any]]:
        """
        Busca productos según una consulta de texto.
        """
        print(f"Buscando productos con consulta: {query} y límite: {limit}")
        query_str = f"{PRODUCT_FIELDS_FRAGMENT}\n{SEARCH_PRODUCTS_QUERY}"
        variables = {"query": query, "limit": limit}
        response_data = make_graphql_request(shop_domain, access_token, query_str, variables)
        products = response_data.get("products", {}).get("edges", [])
        return [add_extra_product_info(edge["node"]) for edge in products]