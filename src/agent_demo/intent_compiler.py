from __future__ import annotations

import json
from typing import Literal

from openai import AzureOpenAI
from pydantic import BaseModel, Field

from .config import AzureOpenAISettings, load_azure_settings


class DataFieldSpec(BaseModel):
    name: str = Field(..., description="Nombre estable del campo en snake_case.")
    description: str = Field(..., description="Qué representa este campo.")
    data_type: Literal["string", "number", "integer", "boolean", "date", "url", "currency", "unknown"]
    required: bool = Field(..., description="Si el campo es imprescindible para considerar válida la extracción.")
    missing_value: str = Field("No disponible", description="Valor a usar si el dato no aparece visible.")


class IntentSpec(BaseModel):
    start_url: str
    start_url_strategy: Literal["user_provided", "inferred_official_site", "generated_search_url"] = Field(
        ...,
        description="Cómo se decidió la URL inicial.",
    )
    start_url_reasoning: str = Field(..., description="Por qué esa URL es un buen punto de partida.")
    user_goal: str
    semantic_objective: str = Field(..., description="Objetivo semántico limpio, independiente del HTML.")
    target_entity: str = Field(..., description="Tipo de entidad que hay que extraer: producto, noticia, partido, oferta, etc.")
    title: str = Field("Reporte del Agente", description="Título corto para informes y notificaciones.")
    emoji: str = Field("🚀", description="Emoji representativo para informes y notificaciones.")
    expected_quantity: int | None = Field(None, description="Cantidad esperada si el usuario la especifica.")
    fields: list[DataFieldSpec]
    filters: list[str] = Field(default_factory=list)
    ranking_or_sorting: str | None = None
    validation_rules: list[str] = Field(default_factory=list)
    navigation_strategy: list[str] = Field(default_factory=list)
    instruction: str = Field(
        "",
        description="Instrucción concreta que la Fase 3 inyectará en el extractor LLM sobre el Markdown destilado.",
    )
    extraction_contract: str = Field(..., description="Contrato de salida que deberá respetar el extractor.")
    no_selector_reason: str = Field(..., description="Explica por qué no depende de selectores CSS/XPath rígidos.")


SYSTEM_PROMPT = """
Eres el compilador semántico de un agente visual de web scraping.
Tu tarea no es extraer datos todavía. Tu tarea es convertir una petición en español llano
en una especificación de intención que otro agente podrá ejecutar sobre un navegador.

Reglas:
- No inventes datos concretos de la web.
- No uses selectores CSS, XPath, clases HTML ni IDs.
- Describe objetivos semánticos, entidades, campos, filtros y validaciones.
- Si el usuario no proporciona URL, debes proponer una URL inicial razonable.
- Si conoces claramente la web oficial, usa esa web como start_url y marca start_url_strategy como inferred_official_site.
- Si no estás seguro de la web oficial, genera una URL de búsqueda web razonable y marca start_url_strategy como generated_search_url.
- Las URL de búsqueda deben estar listas para abrirse en navegador, por ejemplo https://www.google.com/search?q=...
- No devuelvas start_url vacío.
- Si falta información en la petición, crea una especificación razonable y marca los campos críticos.
- Rellena instruction con una orden directa para extraer los elementos pedidos desde Markdown limpio.
- Rellena title y emoji para que un reporte móvil sea reconocible de un vistazo.
- La salida debe ser JSON válido siguiendo el esquema solicitado.
"""


def compile_intent(
    start_url: str | None,
    user_prompt: str,
    azure: AzureOpenAISettings | None = None,
) -> IntentSpec:
    settings = azure or load_azure_settings()
    client = AzureOpenAI(
        api_key=settings.api_key,
        api_version=settings.api_version,
        azure_endpoint=settings.endpoint,
    )

    response = client.chat.completions.create(
        model=settings.deployment,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT.strip()},
            {
                "role": "user",
                "content": (
                    f"URL de partida: {start_url}\n"
                    f"Petición del usuario: {user_prompt}\n\n"
                    "Compila esta intención para un agente visual. "
                    "Si la URL de partida está vacía o es None, decide tú el mejor punto de partida.\n"
                    "Devuelve solo JSON válido compatible con este esquema Pydantic:\n"
                    f"{json.dumps(IntentSpec.model_json_schema(), ensure_ascii=False)}"
                ),
            },
        ],
    )

    content = response.choices[0].message.content
    if not content:
        raise RuntimeError("Azure GPT-4o no devolvió contenido para la intención.")

    return IntentSpec.model_validate(json.loads(content))
