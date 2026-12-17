# Sitios Históricos

Plataforma para registrar y consultar sitios históricos. Proyecto grupal de la Facultad de Informática, UNLP (Grupo 41).

- `admin/`: aplicación Flask y API, con PostgreSQL/PostGIS y MinIO.
- `portal/`: portal de consulta en Vue y Vite.
- `calculator/`: ejercicio inicial del grupo. Felipe Niño Gómez completó la calculadora en el merge request «Calculadora terminada».

## Demo local

1. Prepará una base PostgreSQL exclusiva para la demo, habilitá PostGIS (`CREATE EXTENSION IF NOT EXISTS postgis;`) y creá un bucket MinIO de prueba. Usá Python 3.12+ y Poetry para el backend, y Node.js 20.19+ (rama 20) o 22.12+ para el portal.
2. En `admin/`, copiá `.env.example` como `.env`, completá los valores locales y ejecutá `poetry install`.
3. Para cargar datos ficticios por única vez, activá `AUTO_RESET_DB=True` solo en esa base descartable y ejecutá `poetry run flask run`. Esa opción **borra y vuelve a crear las tablas**. Después dejala en `False` y reiniciá el servidor.
4. En `portal/`, copiá `.env.example` como `.env` y ejecutá `npm ci` seguido de `npm run dev`.

No uses credenciales de producción ni habilites el borrado de la base o de MinIO fuera de una demo descartable. Google OAuth es opcional para la configuración local del portal y requiere credenciales propias.

## Equipo

Matias Lozano, Mateo Ricci, Manuel Tierno, Dante Colli y Felipe Niño Gómez.
