import json
import logging
import azure.functions as func
from db_service import guardar_proveedor

app = func.FunctionApp(http_auth_level=func.AuthLevel.FUNCTION)


@app.route(route="RegistrarProveedor", methods=["POST"])
def registrar_proveedor(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Solicitud recibida para registrar proveedor en PostgreSQL.")

    try:
        body = req.get_json()
    except ValueError:
        return func.HttpResponse(
            json.dumps({"error": "El cuerpo de la petición debe ser un JSON válido."}),
            status_code=400,
            mimetype="application/json",
        )

    campos_obligatorios = ["razon_social", "rfc", "correo_corporativo", "giro_comercial"]
    faltantes = [c for c in campos_obligatorios if not body.get(c)]

    if faltantes:
        return func.HttpResponse(
            json.dumps({"error": f"Faltan campos obligatorios: {', '.join(faltantes)}"}),
            status_code=400,
            mimetype="application/json",
        )

    try:
        resultado = guardar_proveedor(body)
        # Convertir timestamp a string para serializar en JSON
        resultado["fecha_registro"] = resultado["fecha_registro"].isoformat()

        return func.HttpResponse(
            json.dumps({
                "mensaje": "Proveedor registrado exitosamente en PostgreSQL.",
                "proveedor": resultado,
            }),
            status_code=201,
            mimetype="application/json",
        )
    except Exception as e:
        logging.error(f"Error al insertar en PostgreSQL: {str(e)}")
        return func.HttpResponse(
            json.dumps({"error": "Error interno al guardar en base de datos.", "detalle": str(e)}),
            status_code=500,
            mimetype="application/json",
        )
