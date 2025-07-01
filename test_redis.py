
import redis

try:
    client = redis.Redis(host="localhost", port=6379)
    print("Conexión exitosa:", client.ping())
    client.set("test_key", "test_value")
    print("Valor de test_key:", client.get("test_key").decode())
    keys = client.keys("*teststore-denilson.myshopify.com_test*")
    print("Claves relacionadas:", keys)
    for key in keys[:5]:
        key_type = client.type(key).decode()
        print(f"Tipo de {key}: {key_type}")
        if key_type == "ReJSON-RL":
            print(f"Contenido de {key}:", client.execute_command("JSON.GET", key))
        else:
            print(f"Contenido de {key}:", client.get(key))
    client.close()
except Exception as e:
    print("Error al conectar:", str(e))