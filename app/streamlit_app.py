from __future__ import annotations

import asyncio
from pathlib import Path
import sys

import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agent_demo.extractor import extract_structured_data
from agent_demo.intent_compiler import IntentSpec, compile_intent
from agent_demo.navigation import NavigationSnapshot, navigate_intent
from agent_demo.notifier import enviar_reporte_telegram


st.set_page_config(
    page_title="Agente visual de scraping",
    page_icon="🧭",
    layout="wide",
)


def render_intent(intent: IntentSpec) -> None:
    st.subheader("Fase 1: intención semántica compilada")
    left, right = st.columns([1.05, 0.95], gap="large")

    with left:
        st.markdown(f"**URL inicial:** `{intent.start_url}`")
        st.markdown(f"**Estrategia de URL:** `{intent.start_url_strategy}`")
        st.caption(intent.start_url_reasoning)
        st.markdown(f"**Objetivo:** {intent.semantic_objective}")
        st.markdown(f"**Entidad objetivo:** `{intent.target_entity}`")
        if intent.expected_quantity:
            st.markdown(f"**Cantidad esperada:** `{intent.expected_quantity}`")
        if intent.ranking_or_sorting:
            st.markdown(f"**Orden / ranking:** {intent.ranking_or_sorting}")

        st.markdown("**Campos a extraer**")
        st.dataframe(
            [
                {
                    "campo": field.name,
                    "tipo": field.data_type,
                    "obligatorio": field.required,
                    "si falta": field.missing_value,
                    "descripción": field.description,
                }
                for field in intent.fields
            ],
            use_container_width=True,
            hide_index=True,
        )

    with right:
        st.markdown("**Cómo razona el agente**")
        st.markdown("**Filtros semánticos**")
        st.write(intent.filters or ["Sin filtros explícitos."])

        st.markdown("**Validación**")
        st.write(intent.validation_rules or ["Validar que los campos requeridos aparezcan o se marquen como no disponibles."])

        st.markdown("**Estrategia de navegación**")
        st.write(intent.navigation_strategy or ["Observar la página, localizar contenido relevante y avanzar solo si aporta información."])

        st.info(intent.no_selector_reason)

    with st.expander("Ver contrato JSON generado en Fase 1"):
        st.code(intent.model_dump_json(indent=2), language="json")


def render_navigation(snapshot: NavigationSnapshot) -> None:
    st.subheader("Fase 2: navegación autónoma y destilación")

    metrics = st.columns(4)
    metrics[0].metric("Estado", "OK" if snapshot.success else "Error")
    metrics[1].metric("HTTP", snapshot.status_code or "N/D")
    metrics[2].metric("HTML limpio", f"{snapshot.cleaned_html_chars:,} chars")
    metrics[3].metric("Markdown", f"{snapshot.markdown_chars:,} chars")

    st.markdown(f"**URL solicitada:** `{snapshot.requested_url}`")
    st.markdown(f"**URL final:** `{snapshot.final_url}`")

    st.markdown("**Tecnologías activadas**")
    st.write(snapshot.technologies)

    if snapshot.error_message:
        st.warning(snapshot.error_message)

    left, right = st.columns([1, 1], gap="large")
    with left:
        st.markdown("**Captura renderizada**")
        if snapshot.screenshot_bytes:
            st.image(snapshot.screenshot_bytes, use_container_width=True)
        else:
            st.info("No se generó screenshot en esta ejecución.")

    with right:
        st.markdown("**Markdown destilado para el LLM**")
        preview = snapshot.markdown[:5000] if snapshot.markdown else "Sin contenido Markdown."
        st.text_area("Vista previa", preview, height=520, label_visibility="collapsed")

    with st.expander("Ver Markdown completo"):
        st.code(snapshot.markdown or "Sin contenido Markdown.", language="markdown")


def render_extraction(data: dict, intent: IntentSpec, final_url: str) -> None:
    st.subheader("Fase 3: estructuración semántica")
    st.json(data)

    st.subheader("Fase 4: canalización de alertas en tiempo real")
    send_telegram = st.toggle("Enviar copia al móvil mediante Telegram", value=True)
    notification_key = f"{final_url}:{hash(str(data))}"

    if not send_telegram:
        st.info("Telegram desactivado para esta ejecución.")
        return

    if st.session_state.get("telegram_notification_key") == notification_key:
        status = st.session_state.get("telegram_notification_status", "Enviado")
        if status == "Enviado":
            st.success("Fase 4: Enviado")
        else:
            st.warning(status)
        return

    with st.spinner("Fase 4 activa: Maquetando reporte y enviando notificación push al móvil..."):
        ok, message = enviar_reporte_telegram(
            datos_json=data,
            contrato_fase1=intent,
            url_final=final_url,
        )

    st.session_state["telegram_notification_key"] = notification_key
    st.session_state["telegram_notification_status"] = "Enviado" if ok else message

    if ok:
        st.success("Fase 4: Enviado")
        st.toast("📱 ¡Notificación en tiempo real enviada!")
    else:
        st.warning(f"Fase 4 no enviada: {message}")


def store_navigation_snapshot(snapshot: NavigationSnapshot) -> None:
    st.session_state["navigation_snapshot"] = {
        "requested_url": snapshot.requested_url,
        "final_url": snapshot.final_url,
        "status_code": snapshot.status_code,
        "success": snapshot.success,
        "markdown": snapshot.markdown,
        "cleaned_html_chars": snapshot.cleaned_html_chars,
        "markdown_chars": snapshot.markdown_chars,
        "screenshot_base64": snapshot.screenshot_base64,
        "technologies": snapshot.technologies,
        "error_message": snapshot.error_message,
    }


def run_full_pipeline(start_url: str | None, user_prompt: str) -> None:
    st.session_state.pop("compiled_intent", None)
    st.session_state.pop("navigation_snapshot", None)
    st.session_state.pop("extracted_data", None)
    st.session_state.pop("telegram_notification_key", None)
    st.session_state.pop("telegram_notification_status", None)

    with st.status("Agente en marcha: interpretando, navegando y estructurando datos...", expanded=True) as status:
        st.write("Fase 1: Azure GPT-4o está compilando la intención semántica.")
        intent = compile_intent(
            start_url=start_url,
            user_prompt=user_prompt,
        )
        st.session_state["compiled_intent"] = intent.model_dump()
        st.write(f"Fase 1 completada. URL inicial decidida: {intent.start_url}")

        st.write("Fase 2: Crawl4AI está abriendo navegador, renderizando JavaScript y destilando Markdown.")
        snapshot = asyncio.run(navigate_intent(intent))
        store_navigation_snapshot(snapshot)
        st.write(f"Fase 2 completada. URL final: {snapshot.final_url}")

        st.write("Fase 3 activa: Aplicando el contrato semántico sobre el texto destilado...")
        extraction = extract_structured_data(
            markdown_or_result=snapshot.markdown,
            intent=intent,
            source_url=snapshot.final_url,
        )
        st.session_state["extracted_data"] = extraction.data
        st.write("Fase 3 completada. JSON estructurado listo para consumir.")

        status.update(label="Pipeline completado: datos extraídos y estructurados.", state="complete", expanded=False)


st.title("Agente visual para web scraping inteligente")
st.caption("Fase 1 + Fase 2 + Fase 3 + Fase 4: cerebro semántico, navegador, extractor JSON y alerta móvil")

st.markdown(
    "Escribe qué quieres encontrar y pulsa una sola vez. El agente decide la URL si hace falta, "
    "abre la web con navegador real, limpia el contenido, devuelve JSON estructurado y puede mandar una copia al móvil."
)

with st.form("intent_form"):
    start_url = st.text_input(
        "URL de partida opcional",
        placeholder="Déjalo vacío si quieres que el agente decida dónde empezar",
    )
    user_prompt = st.text_area(
        "Qué necesitas encontrar",
        placeholder="Sácame los 3 productos más vendidos de tecnología con sus precios.",
        height=140,
    )
    submitted = st.form_submit_button("Ejecutar agente completo", type="primary", use_container_width=True)

if submitted:
    if not user_prompt.strip():
        st.error("Necesito al menos una petición en español para ejecutar el agente.")
    else:
        try:
            run_full_pipeline(
                start_url=start_url.strip() or None,
                user_prompt=user_prompt.strip(),
            )
        except Exception as exc:
            st.error("El pipeline automático se ha detenido.")
            st.exception(exc)

if "compiled_intent" in st.session_state:
    st.divider()
    render_intent(IntentSpec.model_validate(st.session_state["compiled_intent"]))

if "navigation_snapshot" in st.session_state:
    st.divider()
    render_navigation(NavigationSnapshot(**st.session_state["navigation_snapshot"]))

if "extracted_data" in st.session_state:
    st.divider()
    st.success("Demo completada: ya tienes datos estructurados listos para la siguiente fase.")
    intent = IntentSpec.model_validate(st.session_state["compiled_intent"])
    snapshot = NavigationSnapshot(**st.session_state["navigation_snapshot"])
    render_extraction(st.session_state["extracted_data"], intent, snapshot.final_url)
