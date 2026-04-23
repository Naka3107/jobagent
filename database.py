def inicializar_db(conn):
    # Conectar — crea el archivo si no existe
    cursor = conn.cursor()

    # Ejecutar SQL
    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS ofertas (
        url TEXT PRIMARY KEY,
        puesto TEXT,
        empresa TEXT,
        ubicacion TEXT,
        puntuacion INTEGER,
        vale_la_pena BOOLEAN,
        motivo TEXT,
        red_flags TEXT,
        anos_experiencia_requeridos INT,
        background_empresa TEXT,
        carta_motivacion TEXT,
        notificada BOOLEAN DEFAULT FALSE,
        procesada_en TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

def url_ya_procesada(url, conn):
    cursor = conn.cursor()
    cursor.execute("SELECT 1 FROM ofertas WHERE url = ?",(url, ))
    return cursor.fetchone() is not None
    
def guardar_oferta(oferta, conn):
    cursor = conn.cursor()
    cursor.execute(
        """INSERT OR IGNORE INTO ofertas
        (url, puesto, empresa, ubicacion, puntuacion, vale_la_pena,
        motivo, red_flags, anos_experiencia_requeridos, background_empresa, carta_motivacion)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (oferta.get("url", ""),
         oferta.get("puesto", ""),
         oferta.get("empresa", ""),
         oferta.get("ubicacion", ""),
         oferta.get("puntuacion", 0),
         oferta.get("vale_la_pena", False),
         oferta.get("motivo", ""),
         oferta.get("red_flags", ""),
         oferta.get("anos_experiencia_requeridos", 0),
         oferta.get("background_empresa", ""),
         oferta.get("carta_motivacion", ""))
    )
        
def obtener_ofertas_sin_notificar(conn):
    cursor = conn.cursor()
    cursor.execute(
    """ SELECT puesto, empresa, ubicacion, url, puntuacion, 
              motivo, red_flags, anos_experiencia_requeridos, background_empresa, carta_motivacion
        FROM ofertas
        WHERE vale_la_pena = 1 AND notificada = 0
        ORDER BY puntuacion DESC
    """)
    return cursor.fetchall()

def marcar_ofertas_notificadas(conn):
    cursor = conn.cursor()
    cursor.execute("UPDATE ofertas SET notificada = 1 WHERE vale_la_pena = 1 AND notificada = 0")
    conn.commit()
