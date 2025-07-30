from typing import List, Dict, Any
from lib.graphql.shopify_graphql import make_graphql_request
from lib.graphql.queries.orders_queries import ORDER_FIELDS_FRAGMENT, GET_ORDERS_BY_EMAIL_QUERY, GET_ORDER_BY_NUMBER_QUERY

class OrderService:
    def __init__(self):
        pass  # No necesitamos SHOPIFY_API_VERSION aquí, se maneja en utils/shopify_graphql

    def get_orders_by_email(self, shop_domain: str, access_token: str, email: str) -> List[Dict[str, Any]]:
        """
        Retorna todas las órdenes asociadas a un email de cliente usando GraphQL.
        Incluye información completa de tracking y fulfillment.
        """
        query = f"{ORDER_FIELDS_FRAGMENT}\n{GET_ORDERS_BY_EMAIL_QUERY}"
        variables = {"email": f"email:{email}"}
        response_data = make_graphql_request(shop_domain, access_token, query, variables)
        orders = response_data.get("orders", {}).get("edges", [])
        print(orders, 'orders')
        return [edge["node"] for edge in orders]

    def get_order_by_number(self, shop_domain: str, access_token: str, order_number: int) -> List[Dict[str, Any]]:
        """
        Retorna el detalle de una orden usando el order_number usando GraphQL.
        Incluye información completa de tracking y fulfillment.
        """
        query = f"{ORDER_FIELDS_FRAGMENT}\n{GET_ORDER_BY_NUMBER_QUERY}"
        variables = {"name": f"name:#{order_number}"}
        response_data = make_graphql_request(shop_domain, access_token, query, variables)
        orders = response_data.get("orders", {}).get("edges", [])
        return [edge["node"] for edge in orders]