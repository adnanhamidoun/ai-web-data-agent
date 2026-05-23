from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from crawl4ai import LLMConfig, LLMExtractionStrategy

from .config import AzureOpenAISettings, load_azure_settings
from .intent_compiler import IntentSpec


TYPE_MAPPING = {
    "string": {"type": "string"},
    "number": {"type": "number"},
    "integer": {"type": "integer"},
    "boolean": {"type": "boolean"},
    "date": {"type": "string", "description_suffix": "Formato de fecha si aparece en el texto."},
    "url": {"type": "string", "format": "uri"},
    "currency": {"type": "string", "description_suffix": "Importe con moneda, tal como aparezca o normalizado si es claro."},
    "unknown": {"type": "string"},
}


@dataclass(frozen=True)
class ExtractionOutput:
    source_url: str
    schema: dict[str, Any]
    instruction: str
    data: dict[str, Any]


def _field_schema(data_type: str, description: str) -> dict[str, Any]:
    mapping = TYPE_MAPPING.get(data_type, TYPE_MAPPING["string"])
    schema = {key: value for key, value in mapping.items() if key != "description_suffix"}
    suffix = mapping.get("description_suffix")
    schema["description"] = f"{description} {suffix}".strip() if suffix else description
    return schema


def build_dynamic_schema(intent: IntentSpec) -> dict[str, Any]:
    properties = {
        field.name: _field_schema(field.data_type, field.description)
        for field in intent.fields
    }
    required = [field.name for field in intent.fields if field.required]

    item_schema = {
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": False,
    }

    return {
        "type": "object",
        "properties": {
            "items": {
                "type": "array",
                "description": f"Lista de entidades extraídas de tipo {intent.target_entity}.",
                "items": item_schema,
            }
        },
        "required": ["items"],
        "additionalProperties": False,
    }


def build_extraction_instruction(intent: IntentSpec) -> str:
    if intent.instruction.strip():
        base_instruction = intent.instruction.strip()
    else:
        base_instruction = intent.extraction_contract.strip() or intent.semantic_objective.strip()

    quantity = f" Extrae como máximo {intent.expected_quantity} elementos." if intent.expected_quantity else ""
    filters = f" Aplica estos filtros semánticos: {', '.join(intent.filters)}." if intent.filters else ""
    sorting = f" Respeta este criterio de orden: {intent.ranking_or_sorting}." if intent.ranking_or_sorting else ""
    validation = (
        f" Reglas de validación: {', '.join(intent.validation_rules)}."
        if intent.validation_rules
        else ""
    )

    return (
        f"{base_instruction}{quantity}{filters}{sorting}{validation} "
        "Devuelve únicamente JSON válido con la clave items. "
        "Si un dato requerido no aparece visible, usa el valor indicado como no disponible o null."
    ).strip()


def _coerce_markdown(markdown_or_result: str | Any) -> str:
    if isinstance(markdown_or_result, str):
        return markdown_or_result

    markdown = getattr(markdown_or_result, "markdown", None)
    if markdown is None:
        return ""

    return (
        getattr(markdown, "fit_markdown", None)
        or getattr(markdown, "raw_markdown", None)
        or str(markdown)
        or ""
    )


def _normalize_blocks(blocks: list[dict[str, Any]] | dict[str, Any]) -> dict[str, Any]:
    if isinstance(blocks, dict):
        if "items" in blocks and isinstance(blocks["items"], list):
            return blocks
        return {"items": [blocks]}

    if len(blocks) == 1 and isinstance(blocks[0], dict) and "items" in blocks[0]:
        return blocks[0]

    return {"items": blocks}


def extract_structured_data(
    markdown_or_result: str | Any,
    intent: IntentSpec,
    source_url: str,
    azure: AzureOpenAISettings | None = None,
) -> ExtractionOutput:
    markdown = _coerce_markdown(markdown_or_result)
    if not markdown.strip():
        raise ValueError("La Fase 3 necesita Markdown destilado de la Fase 2, pero llegó vacío.")

    settings = azure or load_azure_settings()
    schema = build_dynamic_schema(intent)
    instruction = build_extraction_instruction(intent)

    strategy = LLMExtractionStrategy(
        llm_config=LLMConfig(
            provider=settings.provider,
            api_token=settings.api_key,
            base_url=settings.endpoint,
        ),
        instruction=instruction,
        schema=schema,
        extraction_type="schema",
        apply_chunking=False,
        force_json_response=True,
        verbose=True,
        extra_args={
            "api_base": settings.endpoint,
            "api_version": settings.api_version,
        },
    )

    blocks = strategy.run(source_url, [markdown])
    data = _normalize_blocks(blocks)

    return ExtractionOutput(
        source_url=source_url,
        schema=schema,
        instruction=instruction,
        data=json.loads(json.dumps(data, ensure_ascii=False)),
    )
