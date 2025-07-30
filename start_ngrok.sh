#!/bin/bash

# Activar entorno virtual
source venv/bin/activate

# Iniciar ngrok con configuración del archivo
ngrok start --config ngrok.yml backend

echo "Ngrok iniciado con configuración desde ngrok.yml" 