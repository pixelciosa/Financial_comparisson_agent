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


def reset():
    st.session_state.agent.reset()
    st.session_state.messages = [{"role": "assistant", "content": WELCOME}]
    st.session_state.reasoning = []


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

            if result["reasoning"]:
                st.session_state.reasoning.append(result["reasoning"])
                st.rerun()

    st.button("Nueva consulta", on_click=reset, type="secondary")

# ── Reasoning panel ───────────────────────────────────────────────────────────
with col_panel:
    st.markdown("### 🧠 Razonamiento del agente")

    if not st.session_state.reasoning:
        st.info(
            "El razonamiento aparecerá aquí cuando Luca tenga suficiente información "
            "para hacer una recomendación."
        )
    else:
        latest = st.session_state.reasoning[-1]
        st.code(latest, language=None)

        if len(st.session_state.reasoning) > 1:
            with st.expander(f"Razonamientos anteriores ({len(st.session_state.reasoning) - 1})"):
                for r in reversed(st.session_state.reasoning[:-1]):
                    st.code(r, language=None)
                    st.divider()
