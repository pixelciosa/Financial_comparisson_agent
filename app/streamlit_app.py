import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from agent.agent import ComparadorAgent

st.set_page_config(
    page_title="Comparador de Tarjetas · Argentina",
    page_icon="💳",
    layout="wide",
)

WELCOME = (
    "¡Hola! Soy **Luca**, tu asesor de tarjetas de crédito para el mercado argentino. "
    "Para recomendarte las mejores opciones necesito conocer un poco tu situación.\n\n"
    "¿Cuál es tu situación laboral actual? "
    "_(relación de dependencia, monotributista, autónomo, jubilado, etc.)_"
)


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


init_state()

col_chat, col_panel = st.columns([2, 1])

# ── Chat ──────────────────────────────────────────────────────────────────────
with col_chat:
    st.markdown("## 💳 Comparador de Tarjetas de Crédito")
    st.caption("Argentina · datos a abril 2025 · no reemplaza asesoramiento profesional")

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    if user_input := st.chat_input("Contame tu situación..."):
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Analizando..."):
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

# ── Reasoning panel ───────────────────────────────────────────────────────────
with col_panel:
    st.markdown("### 🧠 Razonamiento del agente")

    has_content = st.session_state.reasoning or st.session_state.tool_calls
    if not has_content:
        st.info(
            "El razonamiento y los llamados a tools aparecerán aquí cuando Luca "
            "empiece a procesar tu perfil."
        )
    else:
        if st.session_state.reasoning:
            st.markdown("#### Recomendación")
            st.code(st.session_state.reasoning[-1], language=None)

            if len(st.session_state.reasoning) > 1:
                with st.expander(f"Recomendaciones anteriores ({len(st.session_state.reasoning) - 1})"):
                    for r in reversed(st.session_state.reasoning[:-1]):
                        st.code(r, language=None)
                        st.divider()

        if st.session_state.tool_calls:
            st.markdown("#### Tools ejecutadas")
            for tc in st.session_state.tool_calls:
                with st.expander(f"🔧 `{tc['tool']}`"):
                    st.markdown("**Args:**")
                    st.json(tc["args"])
                    st.markdown("**Result:**")
                    result_data = tc["result"]
                    if isinstance(result_data, list):
                        st.caption(f"{len(result_data)} productos encontrados")
                        st.json([{
                            "id": p["id"],
                            "nombre": p["nombre"],
                            "costo_anual": p.get("costo_anual_ars"),
                        } for p in result_data])
                    else:
                        st.json(result_data)
