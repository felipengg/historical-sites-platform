Grupo41

Integrantes:
- Matias Lozano
- Mateo Ricci
- Manuel Tierno
- Dante Colli
- Felipe Niño Gómez

Como correr localmente:
- Descargar el repositorio
- Comando "poetry install" con la consola ubicada en admin
- Iniciar u obtener acceso a una base de datos postgreSQL
- Generar archivo .env en el directorio base (Usar .envTemplate como ejemplo)
- Ejecutar la aplicación. "flask run" funciona correctamente, pero hay varias alternativas.

Por defecto, el Usuario Superadmin tiene las credenciales:
User: admin@ejemplo.com
Pw: 12345

Todos los usuarios autogenerados utilizan la misma contraseña.

Existen los siguiente comandos CLI para manipular la base de datos:
- flask reset-db
- flask load-db-data
- flask seed-db

Si bien son útiles, estos comandos son redundantes si se tiene la opcíon AUTO_RESET_DB en True en .env