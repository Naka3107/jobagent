JOB AGENT

Programa en python que usa OAuth para conectarse a Gmail, leer ofertas de trabajo que llegan a través de las alertas de trabajo de LinkedIn, y las filtra de acuerdo a tu interés usando el API de Claude. Una vez filtradas y evaluadas las guarda en una base de datos para tenerlas en cuenta y saber si una nueva oferta o empresa ya ha sido evaluada con anterioridad, optimizando los tokens y velocidad del agente de Claude. Devuelve una notificación a tu correo con la lista de ofertas evaluadas y ordenadas por compatibilidad con tu perfil.

Stack: Python 3.12.3, SQLite, Gmail API y Anthropic API

## Instalación
pip install -r requirements.txt

## Configuración
Crea un archivo `.env` con las siguientes variables:
ANTHROPIC_API_KEY (llave de la API de anthropic)
GMAIL_ADDRESS (tu correo)
GMAIL_APP_PASSWORD (contraseña generada con gmail app password)
PERFIL (Tu perfil específico con el que Claude filtrará las ofertas)

Además, necesitas:
- `credentials.json` — generado en Google Cloud Console con acceso a Gmail API
- `token.json` — se genera automáticamente al correr el proyecto por primera vez

Para correrlo, ejecutar main.py