from flask import abort
from geoalchemy2.elements import WKTElement


def _validate_site_form(f):
    # Campos obligatorios
    required = [
        "nombre",
        "descripcion_breve",
        "descripcion_completa",
        "ciudad",
        "provincia",
        "latitud",
        "longitud",
        "estado_conservacion",
        "categoria",
    ]
    missing = [k for k in required if not f.get(k).strip()]
    if missing:
        abort(400, description=f"Faltan campos: {', '.join(missing)}")

    # Tipos
    try:
        lat = float(f["latitud"])
        lng = float(f["longitud"])
    except ValueError:
        abort(400, description="Latitud/Longitud inválidas")

    # Rangos
    if not (-90.0 <= lat <= 90.0):
        abort(400, description="Latitud fuera de rango (-90 a 90)")
    if not (-180.0 <= lng <= 180.0):
        abort(400, description="Longitud fuera de rango (-180 a 180)")

    # Enums
    if f["estado_conservacion"] not in ("Bueno", "Regular", "Malo"):
        abort(400, description="Estado de conservación inválido")

    # Año opcional
    anio_raw = (f.get("anio_inauguracion") or "").strip()
    anio = int(anio_raw) if anio_raw else None

    # Build dict
    return dict(
        nombre=f["nombre"].strip(),
        descripcion_breve=f["descripcion_breve"].strip(),
        descripcion_completa=f["descripcion_completa"].strip(),
        ciudad=f["ciudad"].strip(),
        provincia=f["provincia"].strip(),
        latitud=lat,
        longitud=lng,
        location=WKTElement(f"POINT({lng} {lat})", srid=4326),
        estado_conservacion=f["estado_conservacion"],
        anio_inauguracion=anio,
        categoria=f["categoria"].strip(),
        visible=f.get("visible") == "on",  # checkbox
    )
