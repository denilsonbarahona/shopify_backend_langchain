ORDER_FIELDS_FRAGMENT = """
fragment OrderFields on Order {
    id
    name
    email
    createdAt
    updatedAt
    totalPrice
    subtotalPrice
    totalTax
    currencyCode
    customer {
        id
        email
        firstName
        lastName
    }
    shippingAddress {
        address1
        city
        country
        province
        zip
        phone
    }
    lineItems(first: 10) {
        edges {
            node {
                id
                name
                quantity
                originalUnitPrice
            }
        }
    }
    displayFinancialStatus
    displayFulfillmentStatus
    cancelledAt
    cancelReason
    fulfillments(first: 10) {
        id
        status
        createdAt
        updatedAt
        trackingInfo {
            company
            number
            url
        }
        # Elimina 'lineItems' aquí, no existe en Fulfillment
    }
    shippingLines(first: 10) {
        edges {
            node {
                id
                title
                code
            }
        }
    }
    tags
    note
}
"""

GET_ORDERS_BY_EMAIL_QUERY = """
query ($email: String!) {
    orders(first: 50, query: $email) {
        edges {
            node {
                ...OrderFields
            }
        }
    }
}
"""

GET_ORDER_BY_NUMBER_QUERY = """
query ($name: String!) {
    orders(first: 1, query: $name) {
        edges {
            node {
                ...OrderFields
            }
        }
    }
}
"""