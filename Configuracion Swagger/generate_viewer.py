
import json
import os
import glob

# Configuration
directory = r"c:\Users\daniel.romero\OneDrive - GESTAR INNOVACION S.A.S\Documentos\SIIFA\Configuracion Swagger"
server_url = "http://localhost:5000" # Proxy Local

# HTML Template
html_template = """<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Swagger UI - {title}</title>
    <link rel="stylesheet" type="text/css" href="https://unpkg.com/swagger-ui-dist@5.11.0/swagger-ui.css" />
    <style>
        body {{ margin: 0; padding: 0; }}
        #swagger-ui {{ margin-bottom: 50px; }}
        .info-container {{ background-color: #f8f9fa; padding: 20px; border-bottom: 1px solid #dee2e6; font-family: sans-serif; }}
        .info-container h2 {{ margin-top: 0; color: #333; }}
        .info-container ul {{ margin-top: 5px; }}
        .nav-links {{ margin-bottom: 15px; }}
        .nav-links a {{ margin-right: 15px; text-decoration: none; color: #007bff; font-weight: bold; }}
    </style>
</head>
<body>
    <div class="info-container">
        <h2>{title} (Entorno de Pruebas)</h2>
        <div class="nav-links">
            <a href="swagger_viewer_Seguridad.html">Seguridad</a>
            <a href="swagger_viewer_Contrato.html">Contrato</a>
            <a href="swagger_viewer_Factura.html">Factura</a>
        </div>
        <p>Vista generada automáticamente para pruebas.</p>
        <ul>
             <li><strong>Autenticación:</strong> Use el token obtenido en el módulo de <strong>Seguridad</strong>.</li>
        </ul>
    </div>
    <div id="swagger-ui"></div>
    <script src="https://unpkg.com/swagger-ui-dist@5.11.0/swagger-ui-bundle.js" charset="UTF-8"></script>
    <script src="https://unpkg.com/swagger-ui-dist@5.11.0/swagger-ui-standalone-preset.js" charset="UTF-8"></script>
    <script>
        window.onload = function() {{
            const ui = SwaggerUIBundle({{
                spec: {swagger_json_str},
                dom_id: '#swagger-ui',
                deepLinking: true,
                presets: [
                    SwaggerUIBundle.presets.apis,
                    SwaggerUIStandalonePreset
                ],
                layout: "StandaloneLayout",
                defaultModelsExpandDepth: -1, 
                defaultModelExpandDepth: 1,
                validatorUrl: null,
            }});
            window.ui = ui;
        }};
    </script>
</body>
</html>"""

def generate_viewers():
    # Find all Swagger JSON files
    files = glob.glob(os.path.join(directory, "* - Swagger.json"))
    
    print(f"Found {len(files)} Swagger files.")

    for file_path in files:
        filename = os.path.basename(file_path)
        # Extract module name (e.g., 'Seguridad' from '...API.Seguridad - Swagger.json')
        try:
            module_name = filename.split("API.")[1].split(" -")[0]
        except:
            module_name = filename.replace(".json", "")

        print(f"Processing: {module_name}...")

        # Read JSON
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except Exception as e:
            print(f"Error reading {filename}: {e}")
            continue

        # Inject server URL
        data['servers'] = [{"url": server_url, "description": "Entorno de Pruebas (SisproPreprod)"}]
        
        # Serialize
        swagger_json_str = json.dumps(data)

        # Generate HTML
        output_filename = f"swagger_viewer_{module_name}.html"
        output_path = os.path.join(directory, output_filename)
        
        content = html_template.format(
            title=f"MinSalud SIIFA - {module_name}",
            swagger_json_str=swagger_json_str
        )

        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Created: {output_filename}")
        except Exception as e:
            print(f"Error writing {output_filename}: {e}")

if __name__ == "__main__":
    generate_viewers()
