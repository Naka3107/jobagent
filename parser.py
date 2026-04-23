import base64
from bs4 import BeautifulSoup
import re

def obtener_emails_linkedin(service):
    # Busca emails de LinkedIn con alertas de empleo
    results = service.users().messages().list(
        userId='me',
        q='from:jobalerts-noreply@linkedin.com',
        maxResults=50
    ).execute()
    
    messages = results.get('messages', [])
    emails = []
    
    for msg in messages:
        email = service.users().messages().get(
            userId='me',
            id=msg['id'],
            format='full'
        ).execute()
        emails.append(email)
    
    return emails

def extraer_texto_email(email):
    payload = email.get('payload', {})
    parts = payload.get('parts', [])

    texto = ''

    # Email simple sin partes
    if not parts:
        data = payload.get('body', {}).get('data', '')
        if data:
            texto = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')

    # Email con múltiples partes (HTML + texto)
    for part in parts:
        if part.get('mimeType') == 'text/plain':
            data = part.get('body', {}).get('data', '')
            if data:
                texto += base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
        elif part.get('mimeType') == 'text/html':
            data = part.get('body', {}).get('data','')
            if data:
                html = base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
                texto += BeautifulSoup(html, 'html.parser').get_text()
    
    return texto.strip()

def extraer_urls_linkedin(texto):
    patron = r'https://www\.linkedin\.com/comm/jobs/view/\d+'
    return re.findall(patron, texto)

def marcar_como_leido(service, email_id):
    service.users().messages().modify(
        userId = 'me',
        id = email_id,
        body = {'removeLabelIds':['UNREAD']}
    ).execute()