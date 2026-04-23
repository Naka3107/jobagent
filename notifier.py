import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from database import obtener_ofertas_sin_notificar, marcar_ofertas_notificadas
from dotenv import load_dotenv
from datetime import datetime

def formatear_email(ofertas):
    lines = []
    lines.append(f"JobAgent encontró {len(ofertas)} oferta(s) recomendada(s)\n")
    
    for i, oferta in enumerate(ofertas, 1):
        lines.append(f"{'='*50}")
        lines.append(f"#{i} {oferta[0]} — {oferta[1]}")
        lines.append(f"📍 {oferta[2]}")
        lines.append(f"⭐ Puntuación: {oferta[4]}/10")
        lines.append(f"📅 Experiencia requerida: {oferta[7]} años")  # nuevo
        lines.append(f"✓ {oferta[5]}")
        if oferta[6] and oferta[6] != 'ninguna':
            lines.append(f"⚠ Red flags: {oferta[6]}")
        lines.append(f"\n🔗 {oferta[3]}")
        lines.append(f"\n📋 Empresa: {oferta[8]}")
        lines.append(f"\n✉ Carta de motivación:\n{oferta[9]}")
        lines.append("")
    
    return '\n'.join(lines)

def enviar_notificacion(conn):
    load_dotenv()
    ofertas = obtener_ofertas_sin_notificar(conn)
    if not ofertas:
        print("No hay ofertas nuevas que valgan la pena para notificar")
        return

    # Crea y formatea el correo    
    fromaddr = os.getenv('GMAIL_ADDRESS')
    toaddr = os.getenv('GMAIL_ADDRESS')
    fecha = datetime.now().strftime("%d/%m/%Y")

    email = MIMEMultipart()

    email['From'] = fromaddr
    email['To'] = toaddr
    email['Subject'] = f"JobAgent — Reporte {fecha}"

    ofertas_formateadas = formatear_email(ofertas)
    email.attach(MIMEText(ofertas_formateadas, 'plain'))

    # Envia el correo
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login(fromaddr, os.getenv('GMAIL_APP_PASSWORD'))
    text = email.as_string()
    
    try:
        server.sendmail(fromaddr, toaddr, text)
        server.quit()
        marcar_ofertas_notificadas(conn)
        print("✓ Notificación enviada correctamente")
    except Exception as e:
        print(f"✗ Error enviando notificación: {e}")
        server.quit()