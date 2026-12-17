from src.web import create_app

app = create_app()
print("=== RUTAS REGISTRADAS ===")
[print(f"{rule.rule} -> {rule.endpoint}") for rule in app.url_map.iter_rules()]
