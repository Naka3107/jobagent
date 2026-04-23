from auth import autenticar_gmail
from parser import obtener_emails_linkedin, extraer_texto_email, extraer_urls_linkedin, marcar_como_leido
from database import inicializar_db, url_ya_procesada, guardar_oferta 
from analyzer import analizar_ofertas, analizar_ofertas_mock
from notifier import enviar_notificacion
import sqlite3

def get_conn():
    conn = sqlite3.connect("ofertas.db", timeout=10)
    return conn

def main():
    service = autenticar_gmail()
    conn = get_conn()
    inicializar_db(conn)

    emails = obtener_emails_linkedin(service)
    for email in emails:
        texto = extraer_texto_email(email)
        urls = extraer_urls_linkedin(texto)

        urls_nuevas = [url for url in urls if not (url_ya_procesada(url, conn))]

        if not urls_nuevas:
            print("Todas las ofertas de este email ya procesadas — skip")
            continue

        print(f"{len(urls_nuevas)} URLs nuevas — analizando con Claude...")
    
        ofertas = analizar_ofertas (texto, urls_nuevas)

        for oferta in ofertas:
            if not oferta.get("url"):
                print(f"✗ Claude devolvió oferta sin URL — skip")
                continue
            guardar_oferta(oferta, conn)
            conn.commit()
            print(f"✓ {oferta['puesto']} — {oferta['empresa']} ({oferta['puntuacion']}/10)")
        
        marcar_como_leido(service, email['id'])
        print(f"✓ Email marcado como leído")

    enviar_notificacion(conn)

if __name__ == '__main__':
    main()