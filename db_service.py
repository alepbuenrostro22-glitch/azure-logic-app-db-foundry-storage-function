import os
import psycopg2
from psycopg2.extras import RealDictCursor


def guardar_proveedor(datos: dict) -> dict:
    db_url = os.environ.get("DATABASE_URL")
    if not db_url:
        raise ValueError("La variable de entorno DATABASE_URL no está configurada.")

    query = """
        INSERT INTO proveedores (
            razon_social,
            rfc,
            correo_corporativo,
            giro_comercial,
            nombre_archivo_origen,
            observaciones_ia,
            estatus
        )
        VALUES (%s, %s, %s, %s, %s, %s, 'APROBADO')
        ON CONFLICT (rfc) DO UPDATE SET
            razon_social = EXCLUDED.razon_social,
            correo_corporativo = EXCLUDED.correo_corporativo,
            giro_comercial = EXCLUDED.giro_comercial,
            nombre_archivo_origen = EXCLUDED.nombre_archivo_origen,
            observaciones_ia = EXCLUDED.observaciones_ia,
            fecha_registro = CURRENT_TIMESTAMP
        RETURNING id, razon_social, rfc, estatus, fecha_registro;
    """

    conn = None
    try:
        conn = psycopg2.connect(db_url)
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                query,
                (
                    datos["razon_social"].strip(),
                    datos["rfc"].strip().upper(),
                    datos["correo_corporativo"].strip().lower(),
                    datos["giro_comercial"].strip(),
                    datos.get("nombre_archivo_origen", "desconocido.txt"),
                    datos.get("observaciones_ia", "Validado automáticamente por agente IA"),
                ),
            )
            registro = cur.fetchone()
            conn.commit()
            return dict(registro)
    finally:
        if conn:
            conn.close()
