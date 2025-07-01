import shopify
from config import SHOPIFY_API_VERSION

class OrderService:
    def __init__(self):
        self.api_version = SHOPIFY_API_VERSION

    def get_shop_session(self, shop_domain:str, access_token:str):
        session = shopify.Session(shop_domain, self.api_version)
        session.token = access_token
        return session 
    
    def get_orders_by_email(self, shop_domain: str, access_token: str, email: str):
        """
        Retorna todas las órdenes asociadas a un email de cliente.
        """
        try:
            print(f"Getting orders by email: {email}")
            session = self.get_shop_session(shop_domain, access_token)
            shopify.ShopifyResource.activate_session(session)
            orders = shopify.Order.find(email=email, status="any", limit=50)
            shopify.ShopifyResource.clear_session()
            return [order.to_dict() for order in orders]
        except Exception as e:
            print(f"Error getting orders by email: {e}")
            return [] 

    def get_order_by_number(self, shop_domain: str, access_token: str, order_number: int):
        """
        Retorna el detalle de una orden usando el order_number.
        """
        try:
            print(f"Getting order by number: {order_number}")
            session = self.get_shop_session(shop_domain, access_token)
            shopify.ShopifyResource.activate_session(session)
            orders = shopify.Order.find(orderNumber=order_number, status="any")
            return [order.to_dict() for order in orders]
        except Exception as e:
            print(f"Error getting order by number: {e}")
            return []
        
    
    