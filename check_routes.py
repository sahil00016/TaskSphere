import json
from app.main import app

routes = []
for route in app.routes:
    routes.append({
        "path": route.path,
        "name": route.name,
        "methods": list(route.methods) if route.methods else [],
        "endpoint": str(route.endpoint)
    })

print(json.dumps(routes, indent=2))