from __future__ import annotations

import os
from typing import Any

import requests
from dotenv import load_dotenv


TELEGRAM_API = "https://api.telegram.org/bot{token}/sendMessage"
DEFAULT_EMOJI = "🚀"
DEFAULT_TITLE = "Reporte del Agente"


def _contract_value(contract: Any, key: str, default: str) -> str:
    if isinstance(contract, dict):
        value = contract.get(key, default)
    else:
        value = getattr(contract, key, default)
    return str(value or default)


def _escape_markdown(value: Any) -> str:
    text = str(value if value is not None else "No disponible")
    for char in ("\\", "*", "_", "`", "["):
        text = text.replace(char, f"\\{char}")
    return text


def _items_from_payload(datos_json: dict[str, Any]) -> list[dict[str, Any]]:
    items = datos_json.get("items", [])
    if isinstance(items, list):
        return [item for item in items if isinstance(item, dict)]
    if isinstance(items, dict):
        return [items]
    return []


def _build_message(datos_json: dict[str, Any], contrato_fase1: Any, url_final: str) -> str:
    emoji = _escape_markdown(_contract_value(contrato_fase1, "emoji", DEFAULT_EMOJI))
    title = _escape_markdown(_contract_value(contrato_fase1, "title", DEFAULT_TITLE).upper())
    safe_url = _escape_markdown(url_final)

    lines = [
        f"*{emoji} {title} {emoji}*",
        f"🌐 *Origen:* {safe_url}",
        "---------------------------------------",
    ]

    items = _items_from_payload(datos_json)[:5]
    if not items:
        lines.append("Sin elementos extraídos.")
        return "\n".join(lines)

    for index, item in enumerate(items, start=1):
        lines.append("")
        lines.append(f"*Elemento {index}*")
        for field_name, value in item.items():
            pretty_name = _escape_markdown(str(field_name).replace("_", " ").title())
            pretty_value = _escape_markdown(value)
            lines.append(f"▪️ *{pretty_name}:* {pretty_value}")

    if len(_items_from_payload(datos_json)) > 5:
        lines.append("")
        lines.append("_Mostrando los 5 primeros elementos para no saturar Telegram._")

    return "\n".join(lines)


def enviar_reporte_telegram(
    datos_json: dict[str, Any],
    contrato_fase1: Any,
    url_final: str,
) -> tuple[bool, str]:
    load_dotenv()

    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("TELEGRAM_CHAT_ID")
    if not token or not chat_id:
        return False, "Faltan credenciales"

    message = _build_message(datos_json, contrato_fase1, url_final)
    try:
        response = requests.post(
            TELEGRAM_API.format(token=token),
            json={
                "chat_id": chat_id,
                "text": message,
                "parse_mode": "Markdown",
                "disable_web_page_preview": True,
            },
            timeout=15,
        )
    except requests.RequestException as exc:
        return False, f"No se pudo contactar con Telegram: {exc}"

    if not response.ok:
        try:
            detail = response.json().get("description", response.text)
        except ValueError:
            detail = response.text
        return False, f"Telegram devolvió error {response.status_code}: {detail}"

    return True, "Enviado"
