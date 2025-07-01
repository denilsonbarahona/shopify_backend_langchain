# Shopify Chatbot

Este es un chatbot para Shopify desarrollado con Python y FastAPI.

## Requisitos

- Python 3.8+
- pip (gestor de paquetes de Python)

## Instalación

1. Clonar el repositorio
2. Crear un entorno virtual:

```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. Instalar las dependencias:

```bash
pip install -r requirements.txt
```

4. Crear un archivo `.env` con las siguientes variables:

```
SHOPIFY_API_KEY=tu_api_key
SHOPIFY_API_SECRET=tu_api_secret
SHOPIFY_SHOP_URL=tu_tienda.myshopify.com
```

## Ejecución

Para iniciar el servidor:

```bash
uvicorn main:app --reload
```

El servidor estará disponible en `http://localhost:8000`
