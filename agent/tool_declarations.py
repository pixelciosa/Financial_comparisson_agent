from google.genai import types

TOOL_DECLARATIONS = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="search_products",
            description=(
                "Filtra las tarjetas de crédito disponibles según el perfil del usuario. "
                "Llamala en cuanto tengas situación laboral e ingreso. No esperes todas las preguntas."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "situacion_laboral": types.Schema(
                        type=types.Type.STRING,
                        description="Situación laboral del usuario",
                        enum=[
                            "relacion_dependencia",
                            "monotributo",
                            "autonomo",
                            "jubilado",
                            "sin_ingresos_formales",
                        ],
                    ),
                    "ingreso_mensual_ars": types.Schema(
                        type=types.Type.INTEGER,
                        description="Ingreso mensual aproximado en pesos argentinos",
                    ),
                    "uso_principal": types.Schema(
                        type=types.Type.STRING,
                        description="Uso principal de la tarjeta",
                        enum=["supermercados", "viajes", "online", "cuotas", "consumo_general"],
                    ),
                    "sin_costo_anual": types.Schema(
                        type=types.Type.BOOLEAN,
                        description="True si el usuario quiere evitar costo anual",
                    ),
                },
            ),
        ),
        types.FunctionDeclaration(
            name="get_product_details",
            description="Obtiene todos los detalles de una tarjeta específica por su ID.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "product_id": types.Schema(
                        type=types.Type.STRING,
                        description=(
                            "ID del producto. Valores válidos: uala-mastercard, naranja-x-visa, "
                            "mercadopago-visa, brubank-mastercard, bna-visa-clasica, bbva-visa-gold, "
                            "galicia-mastercard-gold, santander-visa-clasica, "
                            "santander-mastercard-platinum, ciudad-mastercard-clasica"
                        ),
                    ),
                },
                required=["product_id"],
            ),
        ),
        types.FunctionDeclaration(
            name="calculate_monthly_cost",
            description=(
                "Calcula el costo neto mensual estimado de una tarjeta dado el gasto mensual del usuario. "
                "Útil para comparar opciones con costo anual + cashback vs. sin costo y sin cashback."
            ),
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "product_id": types.Schema(
                        type=types.Type.STRING,
                        description="ID del producto",
                    ),
                    "gasto_mensual_ars": types.Schema(
                        type=types.Type.INTEGER,
                        description="Gasto mensual estimado del usuario en pesos argentinos",
                    ),
                },
                required=["product_id", "gasto_mensual_ars"],
            ),
        ),
    ]
)
