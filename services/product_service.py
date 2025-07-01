import shopify
from config import SHOPIFY_API_VERSION

class ProductService:
    def __init__(self):
        self.api_version = SHOPIFY_API_VERSION

    def get_shop_session(self, shop_domain:str, access_token:str):
        session = shopify.Session(shop_domain, self.api_version)
        session.token = access_token
        return session 
    
    def get_products(self, shop_domain:str, access_token:str, limit: int = 5):
        print(f"Getting products with limit: {limit}")
        session = self.get_shop_session(shop_domain, access_token)
        shopify.ShopifyResource.activate_session(session)
        products = shopify.Product.find(limit=limit)
        shopify.ShopifyResource.clear_session()
        print(f"all products: {[product.to_dict() for product in products]}")
        return [product.to_dict() for product in products]

    def get_product_by_id(self, shop_domain:str, access_token:str, product_id:int):
        print(f"Getting product with id: {product_id}")
        session = self.get_shop_session(shop_domain, access_token)
        shopify.ShopifyResource.activate_session(session)
        product = shopify.Product.find(product_id)
        shopify.ShopifyResource.clear_session()
        print(f"Product: {product}")
        return product

    def search_products(self, shop_domain:str, access_token:str, query: str, limit: int =5):
        print(f"Searching for products with query: {query} and limit: {limit}")
        session = self.get_shop_session(shop_domain, access_token)
        shopify.ShopifyResource.activate_session(session)
        products = shopify.Product.search(query, limit=limit)
        shopify.ShopifyResource.clear_session()
        print(f"Product: {products.to_dict()}")
        return [product.to_dict() for product in products]

