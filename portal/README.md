# Portal de Sitios Históricos

Interfaz Vue para explorar los sitios y consultar sus detalles. Proyecto del Grupo 41 de la Facultad de Informática, UNLP. La administración y la API están en `../admin/`.

## Demo local

1. Levantá la API según el [README principal](../README.md#demo-local).
2. Usá Node.js 20.19+ (rama 20) o 22.12+. En esta carpeta, copiá `.env.example` como `.env`.
3. Ejecutá `npm ci` y `npm run dev`. Abrí la dirección que indica Vite.

`VITE_API_URL` debe terminar en `/api`. Para comprobar que el portal compila, ejecutá `npm run build`. La autenticación con Google requiere credenciales de OAuth propias; no guardes secretos del servidor en variables `VITE_*`.
