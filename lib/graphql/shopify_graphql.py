import requests
import logging
from typing import Dict, Any, Optional
from config import SHOPIFY_API_VERSION
from requests.exceptions import HTTPError, JSONDecodeError

logger = logging.getLogger(__name__)

def make_graphql_request(shop_domain: str, access_token: str, query: str, variables: Optional[Dict[str, Any]] = None, is_admin: bool = True) -> Dict[str, Any]:
    """
    Envía una solicitud GraphQL a Shopify (Admin o Storefront API).
    """
    try:
        endpoint = "/admin/api" if is_admin else "/api"
        url = f"https://{shop_domain}{endpoint}/{SHOPIFY_API_VERSION}/graphql.json"
        headers = {
            "Content-Type": "application/json",
            "X-Shopify-Access-Token" if is_admin else "X-Shopify-Storefront-Access-Token": access_token
        }
        payload: Dict[str, Any] = {"query": query}
        if variables:
            payload["variables"] = variables

        response = requests.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
        print(data, 'data')
        if "errors" in data:
            print(f"Errores GraphQL: {data['errors']}")
            return {}

        return data.get("data", {})
    except Exception as e:
        print(f"Error al realizar la solicitud GraphQL: {e}")
        return {}


def make_rest_request(
    shop_domain: str,
    endpoint: str,
    method: str = "POST",
    payload: Optional[Dict[str, Any]] = None,
    access_token: Optional[str] = None,
    is_admin: bool = True
) -> Dict[str, Any]:
    """
    Envía una solicitud REST a Shopify.
    """
    try:
        api_path = "/admin/api" if is_admin else "/api"
        # Ajustar URL para OAuth, que no usa la versión de API
        if endpoint == "/admin/oauth/access_token":
            url = f"https://{shop_domain}{endpoint}"
        else:
            url = f"https://{shop_domain}{api_path}/{SHOPIFY_API_VERSION}/{endpoint}"
        
        headers = {"Content-Type": "application/json"}
        if access_token:
            headers["X-Shopify-Access-Token" if is_admin else "X-Shopify-Storefront-Access-Token"] = access_token

        logger.debug(f"Enviando solicitud {method} a {url} con payload: {payload}")
        
        if method.upper() == "POST":
            response = requests.post(url, json=payload, headers=headers)
        else:
            response = requests.get(url, params=payload, headers=headers)

        response.raise_for_status()
        
        try:
            data = response.json()
        except JSONDecodeError as e:
            logger.error(f"Error al parsear JSON: {e}. Código de estado: {response.status_code}, Respuesta: {response.text}")
            return {}

        if "errors" in data:
            logger.error(f"Errores REST: {data['errors']}. Código de estado: {response.status_code}")
            return {}

        logger.debug(f"Respuesta exitosa: {data}")
        return data
    except HTTPError as e:
        logger.error(f"Error HTTP en solicitud REST: {e}, Código: {e.response.status_code}, Respuesta: {e.response.text}")
        return {}
    except Exception as e:
        logger.error(f"Error al realizar la solicitud REST: {e}")
        return {}