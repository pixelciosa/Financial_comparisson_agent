import json
from pathlib import Path

DATA_PATH = Path(__file__).parent.parent / "data" / "products.json"


def _load_products() -> list[dict]:
    with open(DATA_PATH, encoding="utf-8") as f:
        return json.load(f)["productos"]


def search_products(
    situacion_laboral: str | None = None,
    ingreso_mensual_ars: int | None = None,
    uso_principal: str | None = None,
    sin_costo_anual: bool = False,
) -> list[dict]:
    results = []
    for p in _load_products():
        req = p["requisitos"]
        costos = p["costos"]
        beneficios = p["beneficios"]

        if situacion_laboral and req["tipos_empleo_aceptados"]:
            if situacion_laboral not in req["tipos_empleo_aceptados"]:
                continue

        if ingreso_mensual_ars and req["ingreso_minimo_ars"]:
            if ingreso_mensual_ars < req["ingreso_minimo_ars"]:
                continue

        if sin_costo_anual:
            if costos["costo_anual_ars"] > 0 and not costos["primer_año_gratis"]:
                continue

        results.append({
            "id": p["id"],
            "nombre": p["nombre"],
            "emisor": p["emisor"],
            "categoria": p["categoria"],
            "costo_anual_ars": costos["costo_anual_ars"],
            "primer_año_gratis": costos["primer_año_gratis"],
            "ingreso_minimo_ars": req["ingreso_minimo_ars"],
            "cashback_porcentaje": beneficios.get("cashback_porcentaje"),
            "cuotas_sin_interes": beneficios["cuotas_sin_interes"]["disponible"],
            "max_cuotas": beneficios["cuotas_sin_interes"]["max_cuotas"],
            "beneficios_viaje": beneficios["beneficios_viaje"],
            "acceso_lounges": beneficios["acceso_lounges"],
            "ideal_para": p["info"]["ideal_para"],
            "descripcion_corta": p["info"]["descripcion_corta"],
        })

    return results


def get_product_details(product_id: str) -> dict:
    for p in _load_products():
        if p["id"] == product_id:
            return p
    return {"error": f"Producto '{product_id}' no encontrado"}


def calculate_monthly_cost(product_id: str, gasto_mensual_ars: int) -> dict:
    for p in _load_products():
        if p["id"] != product_id:
            continue

        costos = p["costos"]
        beneficios = p["beneficios"]

        costo_mensual_fijo = costos.get("costo_mensual_ars") or 0
        costo_anual = costos.get("costo_anual_ars") or 0
        costo_mensual_anualizado = round(costo_anual / 12)
        cashback_pct = beneficios.get("cashback_porcentaje") or 0
        cashback_estimado = round(gasto_mensual_ars * cashback_pct / 100)
        costo_neto = costo_mensual_fijo + costo_mensual_anualizado - cashback_estimado

        return {
            "product_id": product_id,
            "nombre": p["nombre"],
            "gasto_mensual_ars": gasto_mensual_ars,
            "costo_mensual_fijo_ars": costo_mensual_fijo,
            "costo_anual_mensualizado_ars": costo_mensual_anualizado,
            "cashback_estimado_ars": cashback_estimado,
            "costo_neto_mensual_ars": costo_neto,
            "nota": "Valores estimados. Verificá en el sitio del emisor.",
        }

    return {"error": f"Producto '{product_id}' no encontrado"}
