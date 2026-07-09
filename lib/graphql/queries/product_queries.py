PRODUCT_FIELDS_FRAGMENT = """
fragment ProductFields on Product {
    id
    title
    description
    handle
    productType
    vendor
    totalInventory
    tags
    onlineStoreUrl
    onlineStorePreviewUrl
    hasOnlyDefaultVariant
    compareAtPriceRange {
        minVariantCompareAtPrice { amount currencyCode }
        maxVariantCompareAtPrice { amount currencyCode }
    }
    priceRangeV2 {
        minVariantPrice {
            amount
            currencyCode
        }
        maxVariantPrice {
            amount
            currencyCode
        }
    }
    images(first: 5) {
        edges {
            node {
                id
                src
                altText
            }
        }
    }
    variants(first: 5) {
        edges {
            node {
                id
                title
                price
                compareAtPrice
                inventoryQuantity
            }
        }
    }
}
"""

GET_PRODUCTS_QUERY = """
query ($limit: Int!) {
    products(first: $limit) {
        edges {
            node {
                ...ProductFields
            }
        }
    }
}
"""

GET_PRODUCT_BY_ID_QUERY = """
query ($id: ID!) {
    product(id: $id) {
        ...ProductFields
    }
}
"""

SEARCH_PRODUCTS_QUERY = """
query ($query: String!, $limit: Int!) {
    products(first: $limit, query: $query) {
        edges {
            node {
                ...ProductFields
            }
        }
    }
}
"""