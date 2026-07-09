from typing import Dict, Any


def get_product_price_and_compare_price(product: Dict[str, Any]) -> tuple[float, float]:

    variants = product.get("variants", {}).get("edges", [])
    
    # Si no hay variaciones, usar el precio del producto
    if not variants:
        price_range = product.get("priceRangeV2", {})
        min_price = price_range.get("minVariantPrice", {}).get("amount", "0.0")
        compare_price_range = product.get("compareAtPriceRange", {})
        min_compare_price = compare_price_range.get("minVariantCompareAtPrice", {}).get("amount", "0.0")
        
        product_price = float(min_price)
        compare_price = float(min_compare_price) if min_compare_price != "0.0" else product_price
        return product_price, compare_price
    
    # Si hay variaciones, analizar los precios
    variant_prices = []
    
    for variant_edge in variants:
        variant = variant_edge["node"]
        price_str = variant.get("price", "0.0")
        compare_at_price_str = variant.get("compareAtPrice")
        
        price = float(price_str)
        if price > 0:
            # Si compareAtPrice es None o "0.00", usar el precio normal
            if compare_at_price_str is None or compare_at_price_str == "0.00":
                compare_price = price
            else:
                compare_price = float(compare_at_price_str)
            
            variant_prices.append((price, compare_price))
    
    if not variant_prices:
        return 0.0, 0.0
    
    # Si todos los precios son iguales
    unique_prices = set(price for price, _ in variant_prices)
    if len(unique_prices) == 1:
        price = variant_prices[0][0]
        # Para el compare_price, elegir el menor entre todos los compare_at_price
        compare_prices = [compare_price for _, compare_price in variant_prices]
        compare_price = min(compare_prices)
        return price, compare_price
    
    # Si hay diferentes precios, elegir el precio menor y su compare_at_price correspondiente
    min_price_variant = min(variant_prices, key=lambda x: x[0])
    return min_price_variant[0], min_price_variant[1]


def calculate_max_discount_percentage(product: Dict[str, Any]) -> float:

    variants = product.get("variants", {}).get("edges", [])
    if not variants:
        return 0.0
    
    max_discount = 0.0
    
    for variant_edge in variants:
        variant = variant_edge["node"]
        price = float(variant.get("price", 0))
        compare_at_price = variant.get("compareAtPrice")
        
        if compare_at_price and price > 0:
            compare_price = float(compare_at_price)
            if compare_price > price:
                discount_percentage = ((compare_price - price) / compare_price) * 100
                max_discount = max(max_discount, discount_percentage)
    
    return round(max_discount, 1)


def add_extra_product_info(product: Dict[str, Any]) -> Dict[str, Any]:
    price, compare_price = get_product_price_and_compare_price(product)
    discount_percentage = calculate_max_discount_percentage(product)
    
    product["price"] = price
    product["compare_at_price"] = compare_price
    product["discount_percentage"] = discount_percentage
    
    return product 