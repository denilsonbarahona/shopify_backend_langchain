from typing import List, Dict, Any, Sequence
from lib.graphql.shopify_graphql import make_graphql_request
from lib.graphql.queries.cart_queries import (
    CART_FIELDS_FRAGMENT,
    GET_CART_BY_ID_QUERY,
    CREATE_CART_MUTATION,
    UPDATE_CART_MUTATION,
    ADD_CART_LINES_MUTATION,
    DELETE_CART_LINES_MUTATION,
    GET_ABANDONED_ORDERS_QUERY,
    ABANDONED_ORDERS_FIELDS_FRAGMENT
)
import logging
import json
from lib.types import CartLineItem, CartItemUpdate

logger = logging.getLogger(__name__)

class CartService:
    def __init__(self):
        pass

    def get_cart_by_id(self, shop_domain: str, access_token: str, cart_id: str) -> Dict[str, Any]:
        """
        Obtiene un carrito por su ID usando la Storefront API.
        """
        if not cart_id.startswith("gid://shopify/Cart/"):
            logger.error("ID de carrito inválido")
            raise ValueError("ID de carrito inválido")
        logger.info("Obteniendo carrito por ID")
        query = f"{CART_FIELDS_FRAGMENT}\n{GET_CART_BY_ID_QUERY}"
        variables = {"id": cart_id}
        response_data = make_graphql_request(shop_domain, access_token, query, variables, is_admin=False)
        cart = response_data.get("node", {})
        return cart if cart else {}

    def create_cart(self, shop_domain: str, storefront_access_token: str, items: list[CartLineItem], email: str | None = None) -> dict:
        """
        Crea un carrito en el storefront con los ítems especificados.
        Ejemplo de items: [{"merchandiseId": "gid://shopify/ProductVariant/123", "quantity": 1}]
        """
        print(items, 'items', email, 'email', type(items), 'type items')
        items_array = []
        if isinstance(items, str):
            if (('merchandiseId' in items and 'quantity' in items)):
                items_array = json.loads(items)
            else:
                items_array = []
        else:
            items_array = items
        query = f"{CART_FIELDS_FRAGMENT}\n{CREATE_CART_MUTATION}"
        cart_input: dict = {"lines": items_array}
        if email:
            cart_input["buyerIdentity"] = {"email": email}
        variables = {"input": cart_input}
        print(variables, 'variables')
        response_data = make_graphql_request(shop_domain, storefront_access_token, query, variables, is_admin=False)
        cart = response_data.get("cartCreate", {}).get("cart", {})
        return cart if cart else {}

    def update_cart(self, shop_domain: str, storefront_access_token: str, cart_id: str, lines: List[CartItemUpdate]) -> Dict[str, Any]:
        """
        Actualiza un carrito en el storefront con nuevas líneas o cantidades.
        Ejemplo de lines: [{"id": "gid://shopify/CartLine/123", "quantity": 2}]
        """
        logger.info("Actualizando carrito")
        query = f"{CART_FIELDS_FRAGMENT}\n{UPDATE_CART_MUTATION}"
        variables = {"cartId": cart_id, "lines": lines}
        response_data = make_graphql_request(shop_domain, storefront_access_token, query, variables, is_admin=False)
        cart = response_data.get("cartLinesUpdate", {}).get("cart", {})
        return cart if cart else {}

    def add_cart_lines(self, shop_domain: str, storefront_access_token: str, cart_id: str, lines: List[CartLineItem]) -> Dict[str, Any]:
        """
        Agrega nuevas líneas a un carrito existente en el storefront.
        Ejemplo de lines: [{"merchandiseId": "gid://shopify/ProductVariant/123", "quantity": 1}]
        """
        logger.info("Agregando líneas al carrito")
        query = f"{CART_FIELDS_FRAGMENT}\n{ADD_CART_LINES_MUTATION}"
        variables = {"cartId": cart_id, "lines": lines}
        response_data = make_graphql_request(shop_domain, storefront_access_token, query, variables, is_admin=False)
        cart = response_data.get("cartLinesAdd", {}).get("cart", {})
        return cart if cart else {}

    def delete_cart(self, shop_domain: str, storefront_access_token: str, cart_id: str, line_ids: List[str]) -> Dict[str, Any]:
        """
        Elimina líneas específicas de un carrito en el storefront.
        Ejemplo de line_ids: ["gid://shopify/CartLine/123"]
        """
        logger.info("Eliminando líneas del carrito")
        query = f"{CART_FIELDS_FRAGMENT}\n{DELETE_CART_LINES_MUTATION}"
        variables = {"cartId": cart_id, "lineIds": line_ids}
        response_data = make_graphql_request(shop_domain, storefront_access_token, query, variables, is_admin=False)
        cart = response_data.get("cartLinesRemove", {}).get("cart", {})
        return cart if cart else {}

    def get_abandoned_orders(self, shop_domain: str, access_token: str, email: str, days_ago: int = 5, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Obtiene órdenes abandonadas/canceladas usando la Admin API.
        Filtros aplicados:
        - Órdenes que pertenecen al email especificado
        - Con estado financiero cancelado
        - Ordenadas por fecha de creación (más recientes primero)
        """
        logger.info(f"Obteniendo órdenes abandonadas para email: {email}")
        
        # Construir la consulta dinámicamente
        dynamic_query = f"""
            {ABANDONED_ORDERS_FIELDS_FRAGMENT}
            query ($limit: Int!) {{
                orders(
                    first: $limit, 
                    sortKey: CREATED_AT, 
                    reverse: true,
                    query: "email:{email} (financial_status:refunded OR financial_status:voided OR financial_status:partially_refunded)"
                ) {{
                    edges {{
                        node {{
                            ...AbandonedOrdersFields
                        }}
                    }}
                }}
            }}
            """
        
        variables = {
            "limit": limit
        }
        response_data = make_graphql_request(shop_domain, access_token, dynamic_query, variables, is_admin=True)
        orders = response_data.get("orders", {}).get("edges", [])
        
        # Filtrar por fecha en Python si es necesario
        if days_ago > 0:
            from datetime import datetime, timedelta
            cutoff_date = datetime.now() - timedelta(days=days_ago)
            filtered_orders = []
            for edge in orders:
                order = edge["node"]
                created_at = datetime.fromisoformat(order["createdAt"].replace("Z", "+00:00"))
                if created_at < cutoff_date:
                    filtered_orders.append(edge)
            return [edge["node"] for edge in filtered_orders]
        
        return [edge["node"] for edge in orders]