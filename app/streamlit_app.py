import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from agent.agent import ComparadorAgent

st.set_page_config(
    page_title="Luca · Comparador de Tarjetas",
    page_icon="💳",
    layout="wide",
)

_CSS = """
<style>
/* Tool trace rows */
.tool-row {
    padding: 7px 0;
    border-bottom: 1px solid #e5e7eb;
}
.tool-name {
    font-family: monospace;
    font-size: 0.82rem;
    font-weight: 700;
    color: #1e3a5f;
}
.tool-meta {
    font-size: 0.79rem;
    color: #6b7280;
    margin-top: 2px;
}

/* Reasoning key-value */
.razon-key {
    font-size: 0.7rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    color: #9ca3af;
    margin-top: 10px;
    margin-bottom: 2px;
}
.razon-val {
    font-size: 0.85rem;
    color: #1f2937;
    line-height: 1.45;
}

/* Product ID badges */
.badge {
    background: #eff6ff;
    color: #1d4ed8;
    border: 1px solid #bfdbfe;
    border-radius: 4px;
    padding: 2px 8px;
    font-family: monospace;
    font-size: 0.78rem;
    margin: 2px;
    display: inline-block;
}
</style>
"""

_TOOL_ICONS = {
    "search_products": "🔍",
    "get_product_details": "📋",
    "calculate_monthly_cost": "🧮",
}

WELCOME = (
    "¡Hola! Soy **Luca**, tu asesor de tarjetas de crédito para el mercado argentino. "
    "Para recomendarte las mejores opciones necesito conocer un poco tu situación.\n\n"
    "¿Cuál es tu situación laboral actual? "
    "_(relación de dependencia, monotributista, autónomo, jubilado, etc.)_"
)


def _describe_tool_call(tc: dict) -> str:
    tool = tc["tool"]
    args = tc["args"]
    result = tc["result"]

    if tool == "search_products":
        n = len(result) if isinstance(result, list) else "?"
        parts = []
        if args.get("situacion_laboral"):
            parts.append(args["situacion_laboral"].replace("_", " "))
        if args.get("ingreso_mensual_ars"):
            parts.append(f"${args['ingreso_mensual_ars']:,}/mes")
        if args.get("uso_principal"):
            parts.append(args["uso_principal"].replace("_", " "))
        suffix = f" · {', '.join(parts)}" if parts else ""
        return f"{n} tarjetas encontradas{suffix}"

    if tool == "get_product_details":
        nombre = (
            result.get("nombre", args.get("product_id", "?"))
            if isinstance(result, dict)
            else args.get("product_id", "?")
        )
        return nombre

    if tool == "calculate_monthly_cost":
        if isinstance(result, dict) and "costo_neto_mensual_ars" in result:
            neto = result["costo_neto_mensual_ars"]
            nombre = result.get("nombre", args.get("product_id", ""))
            label = f"ahorro de ${abs(neto):,}" if neto < 0 else f"costo neto ${neto:,}"
            return f"{nombre} → {label}/mes"
        return args.get("product_id", "?")

    return tool


def _parse_razonamiento(text: str) -> dict:
    result = {}
    for line in text.strip().split("\n"):
        if ":" in line:
            key, _, val = line.partition(":")
            result[key.strip()] = val.strip()
    return result


def _render_reasoning(text: str):
    p = _parse_razonamiento(text)

    if "perfil" in p:
        st.markdown('<div class="razon-key">Perfil detectado</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="razon-val">👤 {p["perfil"]}</div>', unsafe_allow_html=True)

    if "criterios" in p:
        st.markdown('<div class="razon-key">Criterios de selección</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="razon-val">🎯 {p["criterios"]}</div>', unsafe_allow_html=True)

    if "descartadas" in p:
        st.markdown('<div class="razon-key">Descartadas</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="razon-val">❌ {p["descartadas"]}</div>', unsafe_allow_html=True)

    if "top_3" in p:
        ids = [x.strip() for x in p["top_3"].strip("[]").split(",") if x.strip()]
        badges = " ".join(f'<span class="badge">{pid}</span>' for pid in ids)
        st.markdown('<div class="razon-key">Top 3</div>', unsafe_allow_html=True)
        st.markdown(f'<div style="margin-top:4px">{badges}</div>', unsafe_allow_html=True)


def init_state():
    if "agent" not in st.session_state:
        st.session_state.agent = ComparadorAgent()
    if "messages" not in st.session_state:
        st.session_state.messages = [{"role": "assistant", "content": WELCOME}]
    if "reasoning" not in st.session_state:
        st.session_state.reasoning = []
    if "tool_calls" not in st.session_state:
        st.session_state.tool_calls = []


def reset():
    st.session_state.agent.reset()
    st.session_state.messages = [{"role": "assistant", "content": WELCOME}]
    st.session_state.reasoning = []
    st.session_state.tool_calls = []


st.markdown(_CSS, unsafe_allow_html=True)
init_state()

col_chat, col_panel = st.columns([2, 1])

# ── Chat ──────────────────────────────────────────────────────────────────────
with col_chat:
    st.markdown("## 💳 Comparador de Tarjetas de Crédito")
    st.caption("Argentina · datos a abril 2026 · no reemplaza asesoramiento profesional")

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if user_input := st.chat_input("Contame tu situación..."):
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Luca está analizando..."):
                result = st.session_state.agent.send(user_input)

            st.markdown(result["response"])
            st.session_state.messages.append(
                {"role": "assistant", "content": result["response"]}
            )

            updated = False
            if result["reasoning"]:
                st.session_state.reasoning.append(result["reasoning"])
                updated = True
            if result["tool_calls"]:
                st.session_state.tool_calls.extend(result["tool_calls"])
                updated = True
            if updated:
                st.rerun()

    st.button("Nueva consulta", on_click=reset, type="secondary")

# ── Panel ─────────────────────────────────────────────────────────────────────
with col_panel:
    st.markdown("### 🧠 Proceso del agente")

    has_content = st.session_state.reasoning or st.session_state.tool_calls
    if not has_content:
        st.markdown(
            "_Las búsquedas y el razonamiento de Luca aparecerán aquí "
            "a medida que procese tu perfil._"
        )
    else:
        if st.session_state.tool_calls:
            st.markdown("**Búsquedas realizadas**")
            for tc in st.session_state.tool_calls:
                icon = _TOOL_ICONS.get(tc["tool"], "🔧")
                desc = _describe_tool_call(tc)
                st.markdown(
                    f'<div class="tool-row">'
                    f'<div class="tool-name">{icon} {tc["tool"]}</div>'
                    f'<div class="tool-meta">{desc}</div>'
                    f"</div>",
                    unsafe_allow_html=True,
                )

            with st.expander("Ver datos completos", expanded=False):
                for tc in st.session_state.tool_calls:
                    st.markdown(f"**{tc['tool']}**")
                    st.json({"args": tc["args"], "result": tc["result"]})
                    st.divider()

        if st.session_state.reasoning:
            st.markdown("---")
            st.markdown("**Decisión tomada**")
            _render_reasoning(st.session_state.reasoning[-1])

            if len(st.session_state.reasoning) > 1:
                with st.expander(f"Consultas anteriores ({len(st.session_state.reasoning) - 1})"):
                    for r in reversed(st.session_state.reasoning[:-1]):
                        _render_reasoning(r)
                        st.divider()
