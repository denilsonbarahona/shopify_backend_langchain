CART_FIELDS_FRAGMENT = """
fragment CartFields on Cart {
    id
    createdAt
    updatedAt
    buyerIdentity {
        email
    }
    cost {
        totalAmount {
            amount
            currencyCode
        }
        subtotalAmount {
            amount
            currencyCode
        }
        totalTaxAmount {
            amount
            currencyCode
        }
    }
    lines(first: 10) {
        edges {
            node {
                id
                quantity
                merchandise {
                    ... on ProductVariant {
                        id
                        title
                        price {
                            amount
                            currencyCode
                        }
                        compareAtPrice {
                            amount
                            currencyCode
                        }
                        product {
                            title
                        }
                    }
                }
            }
        }
    }
    checkoutUrl
}
"""

ABANDONED_ORDERS_FIELDS_FRAGMENT = """
fragment AbandonedOrdersFields on Order {
    id
    name
    email
    createdAt
    updatedAt
    totalPrice
    subtotalPrice
    currencyCode
    displayFinancialStatus
    displayFulfillmentStatus
    cancelledAt
    cancelReason
    customer {
        id
        email
        firstName
        lastName
    }
    lineItems(first: 5) {
        edges {
            node {
                id
                name
                quantity
                originalUnitPrice
                variant {
                    id
                    title
                    price
                    product {
                        title
                        handle
                    }
                }
            }
        }
    }
}
"""

GET_CART_BY_ID_QUERY = """
query ($id: ID!) {
    node(id: $id) {
        ...CartFields
    }
}
"""

CREATE_CART_MUTATION = """
mutation ($input: CartInput!) {
    cartCreate(input: $input) {
        cart {
            ...CartFields
        }
        userErrors {
            field
            message
        }
    }
}
"""

UPDATE_CART_MUTATION = """
mutation ($cartId: ID!, $lines: [CartLineUpdateInput!]!) {
    cartLinesUpdate(cartId: $cartId, lines: $lines) {
        cart {
            ...CartFields
        }
        userErrors {
            field
            message
        }
    }
}
"""

ADD_CART_LINES_MUTATION = """
mutation ($cartId: ID!, $lines: [CartLineInput!]!) {
    cartLinesAdd(cartId: $cartId, lines: $lines) {
        cart {
            ...CartFields
        }
        userErrors {
            field
            message
        }
    }
}
"""

DELETE_CART_LINES_MUTATION = """
mutation ($cartId: ID!, $lineIds: [ID!]!) {
    cartLinesRemove(cartId: $cartId, lineIds: $lineIds) {
        cart {
            ...CartFields
        }
        userErrors {
            field
            message
        }
    }
}
"""

GET_ABANDONED_ORDERS_QUERY = """
query ($limit: Int!) {
    orders(
        first: $limit, 
        sortKey: CREATED_AT, 
        reverse: true
    ) {
        edges {
            node {
                ...AbandonedOrdersFields
            }
        }
    }
}
"""