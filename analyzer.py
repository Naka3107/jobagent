import anthropic
import json
import os
from dotenv import load_dotenv

load_dotenv()

PERFIL = os.getenv('PERFIL')

PROMPT_TEMPLATE = """
Eres un agente de búsqueda de empleo especializado y ESTRICTO.

MI PERFIL:
{perfil}

IMPORTANTE: Analiza ÚNICAMENTE las ofertas que correspondan 
a estas URLs — ignora el resto:
{urls_a_analizar}

EMAILS A ANALIZAR:
{emails}

REGLAS DE DESCARTE AUTOMÁTICO — vale_la_pena = false si:
1. Piden más de 2 años de experiencia profesional comercial
2. El stack principal es .NET, Java, Node.js, React, PHP, Ruby 
   y NO mencionan Python o Angular como alternativa
3. Piden tecnologías que no tengo: Docker avanzado, Kubernetes, 
   AWS certificado, iOS/Android nativo, XCTest
4. Dicen explícitamente "Senior", "Mid-level", "3+ años", "5+ años"
5. El salario especificado es menor de 24.000€
6. Es empresa confidencial sin información verificable
7. Requiere presencia física fuera de Barcelona/área metropolitana
8. El equipo es principalmente Russian-speaking o requiere idiomas 
   que no domino

STACK COMPATIBLE — puede puntuar alto:
- Python (cualquier framework) ✅
- Flask, FastAPI, Django ✅
- Angular, TypeScript ✅
- Vue.js (similar a Angular, aprendible rápido) ✅
- SQL, SQLite, PostgreSQL, MySQL ✅
- REST API, JWT ✅
- QA/Testing junior con Python o JavaScript ✅
- Git, Postman ✅

STACK INCOMPATIBLE PERO ACEPTABLE si es junior real (≤1 año exp):
- Node.js con JavaScript/TypeScript ← tengo TypeScript
- React ← tengo base Angular/TypeScript
- Java ← tengo base de carrera hace 5 años

STACK DESCARTABLE:
- .NET Core / C# como stack principal
- Java con 2+ años requeridos
- PHP como stack principal
- Ruby/Rails
- iOS/Android nativo

CRITERIOS DE PUNTUACIÓN:
1. 9-10: Python/Flask junior real + remoto UE + salario 24k+
2. 7-8: Stack compatible, junior real (≤1 año), ubicación aceptable
3. 5-6: Stack parcialmente compatible, vale la pena investigar
4. 1-4: vale_la_pena = false — no aplicar

DEFINICIÓN ESTRICTA DE JUNIOR:
- Dice explícitamente "junior", "graduate", "entry level", "early career"
- O pide máximo 1 año de experiencia
- O dice "no se requiere experiencia previa"
- Si pide 2+ años → vale_la_pena = false automáticamente

Para cada oferta devuelve JSON con este formato exacto:
{{
  "ofertas": [
    {{
      "puesto": "nombre del puesto",
      "empresa": "nombre de la empresa",
      "ubicacion": "ciudad/país/remoto",
      "url": "link directo a la oferta",
      "puntuacion": 8,
      "vale_la_pena": true,
      "motivo": "razón específica del encaje",
      "red_flags": "ninguna o descripción",
      "anos_experiencia_requeridos": 0,
      "background_empresa": "descripción breve si la conoces",
      "carta_motivacion": "carta personalizada en español e inglés"
    }}
  ]
}}

Solo devuelve el JSON válido, sin texto adicional.
"""

client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))   

def analizar_ofertas(texto_mails, urls_nuevas):
    urls_str = '\n'.join(urls_nuevas)
    
    prompt = PROMPT_TEMPLATE.format(
        perfil=PERFIL,
        emails=texto_mails,
        urls_a_analizar=urls_str
    )
    
    response = client.messages.create(
        model="claude-haiku-4-5",
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}]
        )    
    try:
        # Limpia posibles backticks que Gemini añade
        texto = response.content[0].text.strip()
        texto = texto.replace('```json', '').replace('```', '').strip()
        resultado = json.loads(texto)
        return resultado.get('ofertas', [])
    except json.JSONDecodeError as e:
        print(f"Error parseando JSON: {e}")
        print(f"Respuesta de Claude: {texto}")
        return []
    
def analizar_ofertas_mock(texto_mails, urls_nuevas):
    return [
        {
            "puesto": "Junior Python Developer",
            "empresa": "TD SYNNEX",
            "ubicacion": "Barcelona",
            "url": urls_nuevas[0] if urls_nuevas else "",
            "puntuacion": 8,
            "vale_la_pena": True,
            "motivo": "Python encaja, junior real, Barcelona",
            "red_flags": "ninguna",
            "background_empresa": "Empresa tech global",
            "carta_motivacion": "Carta de prueba"
        }
    ]