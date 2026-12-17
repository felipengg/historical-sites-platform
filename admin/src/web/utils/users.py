import re
from flask import abort


def _validate_site_form(f):
    # Campos obligatorios
    required = ["nombre", "apellido", "email", "password", "rol"]
    missing = [k for k in required if not f.get(k)]
    if missing:
        abort(400, description=f"Faltan campos: {', '.join(missing)}")

    # Tipos
    # Validacion formato email
    if re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", f["email"]):
        pass
    else:
        abort(400, description="Email inválido")

    # Enums
    # Solo si rol se introdujo como string
    if isinstance(f["rol"], str):
        from src.core.models.Role import Role

        if f["rol"] not in [role.nombre for role in Role.listar_todos()]:
            abort(400, description="Rol inválido")

    # Build dict
    return dict(
        nombre=f["nombre"].strip(),
        apellido=f["apellido"].strip(),
        email=f["email"].strip(),
        password=f["password"].strip(),
        rol=f["rol"].strip(),
    )


## Seria mas correcto recibir un parametro de tipo de request, pero no quiero complejizar la interfaz
def _validate_site_edit_form(f):
    # Campos obligatorios
    required = ["nombre", "apellido", "email", "rol"]
    missing = [k for k in required if not f.get(k)]
    if missing:
        abort(400, description=f"Faltan campos: {', '.join(missing)}")

    # Tipos
    # Validacion formato email
    if re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", f["email"]):
        pass
    else:
        abort(400, description="Email inválido")

    # Enums
    # Solo si rol se introdujo como string
    if isinstance(f["rol"], str):
        from src.core.models.Role import Role

        if f["rol"] not in [role.nombre for role in Role.listar_todos()]:
            abort(400, description="Rol inválido")

    # Build dict
    ret = dict(
        nombre=f["nombre"].strip(),
        apellido=f["apellido"].strip(),
        email=f["email"].strip(),
        rol=f["rol"].strip(),
    )
    if f["password"].strip():
        ret["password"] = f["password"].strip()
    return ret
