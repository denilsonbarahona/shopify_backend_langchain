import shopify
from config import SHOPIFY_API_VERSION

class CartService:
    def __init__(self):
        self.api_version = SHOPIFY_API_VERSION

    def get_shop_session(self, shop_domain:str, access_token:str):
        session = shopify.Session(shop_domain, self.api_version)
        session.token = access_token
        return session 
    
    def get_cart_by_id(self, shop_domain:str, access_token:str, cart_id:int):
        session = self.get_shop_session(shop_domain, access_token)
        shopify.ShopifyResource.activate_session(session)
        cart = shopify.Cart.find(cart_id)
        shopify.ShopifyResource.clear_session()
        return cart.to_dict()

    def create_cart(self, shop_domain:str, access_token:str, cart_id:int):
        session = self.get_shop_session(shop_domain, access_token)
        shopify.ShopifyResource.activate_session(session)
        cart = shopify.Cart.create(cart_id)
        shopify.ShopifyResource.clear_session()
        return cart.to_dict()
    
    def update_cart(self, shop_domain:str, access_token:str, cart_id:int, cart_data:dict):
        session = self.get_shop_session(shop_domain, access_token)
        shopify.ShopifyResource.activate_session(session)
        cart = shopify.Cart.update(cart_id, cart_data)
        shopify.ShopifyResource.clear_session()
        return cart.to_dict()
    
    def delete_cart(self, shop_domain:str, access_token:str, cart_id:int):
        session = self.get_shop_session(shop_domain, access_token)
        shopify.ShopifyResource.activate_session(session)
        cart = shopify.Cart.delete(cart_id)
        shopify.ShopifyResource.clear_session()
        return cart.to_dict()
