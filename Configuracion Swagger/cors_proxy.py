import requests
from flask import Flask, request, Response
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Habilita CORS para todas las rutas

# Configuración
TARGET_URL = 'https://siifa.sispropreprod.gov.co/siifaseg'

@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

@app.route('/', defaults={'path': ''}, methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
@app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'])
def proxy(path):
    if request.method == 'OPTIONS':
        return Response(status=200)

    # La URL base ya tiene 'siifaseg', aseguramos que no haya doble slash o falte uno
    url = f"{TARGET_URL.rstrip('/')}/{path.lstrip('/')}"
    
    # Debug: Imprimir qué se está solicitando
    print(f"🔹 Proxy Request: {request.method} {path}")
    print(f"🔸 Forwarding to: {url}")

    # Copiar headers del cliente, excluyendo el host para evitar confusiones
    headers = {key: value for (key, value) in request.headers if key != 'Host'}
    
    # Realizar la petición al servidor real
    try:
        resp = requests.request(
            method=request.method,
            url=url,
            headers=headers,
            data=request.get_data(),
            cookies=request.cookies,
            allow_redirects=False,
            verify=False # Ignorar errores SSL del servidor destino si los hubiera
        )
        
        print(f"✅ Response Status: {resp.status_code}")

        # Crear la respuesta de Flask copiando headers, status y contenido
        excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection', 'access-control-allow-origin']
        headers = [(name, value) for (name, value) in resp.raw.headers.items()
                   if name.lower() not in excluded_headers]

        response = Response(resp.content, resp.status_code, headers)
        return response
        
    except Exception as e:
        print(f"❌ Error en Proxy: {str(e)}")
        return Response(f"Error en Proxy: {str(e)}", 500)

if __name__ == '__main__':
    print(f"🚀 Proxy corriendo en http://localhost:5000")
    print(f"👉 Apuntando a: {TARGET_URL}")
    app.run(port=5000, debug=True)
