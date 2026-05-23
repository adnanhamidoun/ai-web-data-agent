# Cómo crear un agente de IA para extraer datos de páginas web

> Documento preparado para pegar y adaptar en WordPress Tech Riders.  
> Título recomendado, también usable en Office 365 y YouTube: **Cómo crear un agente de IA para extraer datos de páginas web**

---

## Título SEO

Cómo crear un agente de IA para extraer datos de páginas web

## Categorías sugeridas

- IA generativa
- Big Data
- Programación
- Automatización

## Etiquetas sugeridas

- web scraping
- agentes IA
- Crawl4AI
- Azure OpenAI
- Python
- Streamlit
- extracción de datos

## Palabra clave SEO

agente de IA para web scraping

---

## Entrada

Una IA sin datos no sirve de mucho. Podemos tener un modelo muy potente, una interfaz muy bonita y una buena idea, pero si no conseguimos información útil, limpia y actualizada, el sistema se queda a medias.

Uno de los métodos más utilizados para conseguir datos desde internet es el **web scraping**, que consiste en extraer información de páginas web y transformarla en un formato reutilizable, como JSON, CSV o una tabla.

El problema es que la web moderna no nos lo pone fácil. Muchas páginas cargan contenido con JavaScript, muestran banners de cookies, tienen popups, cambian sus clases CSS constantemente o mezclan el contenido útil con mucho ruido visual.

En este post voy a explicar cómo he construido una pequeña aplicación que permite introducir una petición en lenguaje natural, navegar por una web, limpiar el contenido y extraer datos estructurados usando IA.

El objetivo final es crear un flujo como este:

```text
Petición del usuario
        ↓
Contrato semántico con Azure OpenAI
        ↓
Navegación y limpieza con Crawl4AI
        ↓
Extracción estructurada en JSON
        ↓
Visualización en Streamlit
        ↓
Opcional: envío de alerta por Telegram
```

La idea no es hacer un scraper rígido para una única página, sino construir una base más flexible: un agente que pueda entender qué datos necesitamos y preparar una extracción adaptada a cada caso.

---

## Qué vamos a construir

Vamos a crear una aplicación en Python con Streamlit que funciona en cuatro fases:

1. **Captura de intención**
   El usuario escribe una petición en español, por ejemplo:

   > Busca los tres productos más vendidos de tecnología y extrae nombre, precio y enlace.

2. **Navegación y limpieza**
   El sistema abre la web, renderiza el contenido, elimina ruido y transforma la página en Markdown limpio.

3. **Extracción estructurada**
   Un modelo de lenguaje usa un esquema dinámico para devolver datos en JSON.

4. **Notificación opcional**
   El resultado puede enviarse como resumen a Telegram.

---

## Requisitos previos

Para seguir este tutorial necesitas:

- Python 3.10 o superior.
- Un entorno virtual de Python.
- Una clave de Azure OpenAI o un proveedor equivalente compatible.
- Conocimientos básicos de terminal.
- Conocimientos básicos de Python.

Las librerías principales utilizadas son:

- `streamlit`
- `crawl4ai`
- `openai`
- `pydantic`
- `python-dotenv`
- `requests`

---

## Paso 1: Preparar la estructura del proyecto

Una estructura sencilla y ordenada podría ser esta:

```text
proyecto/
  app/
    streamlit_app.py
  src/
    agent_demo/
      config.py
      intent_compiler.py
      navigation.py
      extractor.py
      notifier.py
  .env
  .env.example
  requirements.txt
```

La carpeta `app/` contiene la interfaz de usuario.

La carpeta `src/agent_demo/` contiene la lógica del agente separada por responsabilidades.

Esta separación es importante porque evita acabar con un único archivo gigante difícil de mantener.

---

## Paso 2: Crear el archivo de dependencias

En `requirements.txt` añadimos:

```text
crawl4ai
python-dotenv
pydantic
streamlit
openai
requests
```

Después instalamos las dependencias:

```powershell
python -m pip install -r requirements.txt
```

Si usas entorno virtual en Windows:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

---

## Paso 3: Configurar variables de entorno

Creamos un archivo `.env` en la raíz del proyecto.

Ejemplo:

```env
AZURE_OPENAI_ENDPOINT=https://tu-recurso.openai.azure.com/
AZURE_OPENAI_API_KEY=tu-clave
AZURE_OPENAI_API_VERSION=2024-08-01-preview
AZURE_OPENAI_GPT4O_DEPLOYMENT=gpt-4o

BROWSER_HEADLESS=true
BROWSER_USE_UNDETECTED=true
BROWSER_VIEWPORT_WIDTH=1440
BROWSER_VIEWPORT_HEIGHT=1000

TELEGRAM_BOT_TOKEN=opcional
TELEGRAM_CHAT_ID=opcional
```

Importante: el archivo `.env` no debe subirse a GitHub, porque contiene claves privadas.

Para compartir la configuración sin secretos, se puede crear `.env.example`:

```env
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=replace-me
AZURE_OPENAI_API_VERSION=2024-08-01-preview
AZURE_OPENAI_GPT4O_DEPLOYMENT=gpt-4o

BROWSER_HEADLESS=true
BROWSER_USE_UNDETECTED=true
BROWSER_VIEWPORT_WIDTH=1440
BROWSER_VIEWPORT_HEIGHT=1000

TELEGRAM_BOT_TOKEN=replace-me
TELEGRAM_CHAT_ID=replace-me
```

---

## Paso 4: Cargar configuración desde Python

Creamos `src/agent_demo/config.py`.

Este módulo se encarga de leer el `.env` y devolver objetos de configuración.

```python
from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class AzureOpenAISettings:
    api_key: str
    endpoint: str
    api_version: str
    deployment: str

    @property
    def provider(self) -> str:
        return f"azure/{self.deployment}"


@dataclass(frozen=True)
class BrowserSettings:
    headless: bool = True
    viewport_width: int = 1440
    viewport_height: int = 1000
    use_undetected: bool = True


def _env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


def load_azure_settings() -> AzureOpenAISettings:
    load_dotenv()

    api_key = os.getenv("AZURE_OPENAI_API_KEY")
    endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    api_version = os.getenv("AZURE_OPENAI_API_VERSION")
    deployment = os.getenv("AZURE_OPENAI_GPT4O_DEPLOYMENT", "gpt-4o")

    if not api_key or not endpoint or not api_version:
        raise RuntimeError("Faltan variables de Azure OpenAI en el archivo .env")

    return AzureOpenAISettings(
        api_key=api_key,
        endpoint=endpoint,
        api_version=api_version,
        deployment=deployment,
    )


def load_browser_settings() -> BrowserSettings:
    load_dotenv()

    return BrowserSettings(
        headless=_env_bool("BROWSER_HEADLESS", True),
        viewport_width=int(os.getenv("BROWSER_VIEWPORT_WIDTH", "1440")),
        viewport_height=int(os.getenv("BROWSER_VIEWPORT_HEIGHT", "1000")),
        use_undetected=_env_bool("BROWSER_USE_UNDETECTED", True),
    )
```

---

## Paso 5: Convertir la petición del usuario en un contrato

El primer módulo importante es el compilador de intención.

La idea es que el usuario no tenga que escribir selectores CSS, XPath ni reglas técnicas. Solo debe explicar qué necesita.

Creamos `src/agent_demo/intent_compiler.py`.

Este módulo usa Azure OpenAI para transformar una petición en un contrato estructurado:

- URL inicial.
- Objetivo semántico.
- Entidad a extraer.
- Campos esperados.
- Reglas de validación.
- Instrucción para la extracción.

Ejemplo de campos:

```json
{
  "target_entity": "producto",
  "fields": [
    {
      "name": "nombre",
      "data_type": "string",
      "required": true
    },
    {
      "name": "precio",
      "data_type": "currency",
      "required": true
    }
  ]
}
```

Este paso es clave porque hace que el sistema dependa del significado de los datos, no de la posición exacta dentro del HTML.

---

## Paso 6: Navegar y limpiar la web con Crawl4AI

Una vez tenemos una URL inicial y un objetivo, necesitamos obtener contenido real de la web.

Aquí es donde entra Crawl4AI.

El problema de usar una petición simple como `requests.get()` es que muchas páginas modernas no devuelven todo el contenido directamente en el HTML inicial.

Problemas habituales:

- Contenido cargado con JavaScript.
- Popups de cookies.
- Banners.
- Menús laterales.
- Scripts y estilos innecesarios.
- Shadow DOM.
- Muchísimo ruido para un modelo de lenguaje.

Crawl4AI ayuda a convertir una página web completa en contenido más limpio, especialmente Markdown.

La idea del módulo `navigation.py` es:

1. Abrir la URL.
2. Renderizar la página.
3. Eliminar ruido.
4. Generar Markdown.
5. Devolver una captura y metadatos útiles.

Salida esperada:

```python
NavigationSnapshot(
    requested_url="https://...",
    final_url="https://...",
    status_code=200,
    success=True,
    markdown="contenido limpio...",
    markdown_chars=12000,
)
```

---

## Paso 7: Extraer JSON con un esquema dinámico

Después de obtener Markdown limpio, necesitamos convertirlo en datos estructurados.

Creamos `src/agent_demo/extractor.py`.

Este módulo usa `LLMExtractionStrategy` de Crawl4AI.

Lo importante es que el esquema no está escrito a mano para un único caso. Se genera dinámicamente a partir del contrato creado en la primera fase.

Por ejemplo, si el usuario pide productos:

```json
{
  "items": [
    {
      "nombre": "DualSense PS5",
      "precio": "69,99 €",
      "url": "https://..."
    }
  ]
}
```

Pero si el usuario pide noticias, el JSON puede tener otros campos:

```json
{
  "items": [
    {
      "titulo": "Nueva actualización de IA",
      "fecha": "2026-05-23",
      "enlace": "https://..."
    }
  ]
}
```

La ventaja es que no necesitamos crear un extractor distinto para cada tipo de página.

---

## Paso 8: Crear la interfaz con Streamlit

La interfaz debe ser sencilla.

El usuario necesita:

- Un campo opcional para URL.
- Un campo para escribir la petición.
- Un botón para ejecutar el agente completo.

Flujo de la app:

```text
Usuario escribe petición
        ↓
Compilar intención
        ↓
Navegar y limpiar web
        ↓
Extraer JSON
        ↓
Mostrar resultado
```

Ejemplo de interfaz:

```python
import streamlit as st

st.title("Agente visual para web scraping inteligente")

start_url = st.text_input("URL de partida opcional")
user_prompt = st.text_area("Qué necesitas encontrar")

if st.button("Ejecutar agente completo"):
    # ejecutar pipeline
    pass
```

Lo más importante para una demo es que el flujo sea automático. El usuario no debería tener que pulsar un botón por cada fase.

---

## Paso 9: Añadir alertas por Telegram

Como mejora opcional, podemos enviar el resultado al móvil.

Creamos `src/agent_demo/notifier.py`.

El módulo:

1. Lee `TELEGRAM_BOT_TOKEN`.
2. Lee `TELEGRAM_CHAT_ID`.
3. Construye un mensaje Markdown.
4. Envía los primeros elementos extraídos.

Ejemplo de mensaje:

```text
🚀 REPORTE DEL AGENTE 🚀
🌐 Origen: https://...
---------------------------------------
▪️ Nombre: DualSense PS5
▪️ Precio: 69,99 €
▪️ URL: https://...
```

Si no hay credenciales, la app no debe fallar. Simplemente debe mostrar un aviso controlado.

---

## Paso 10: Ejecutar la aplicación

Para lanzar Streamlit:

```powershell
.\venv\Scripts\streamlit.exe run app\streamlit_app.py
```

Después abrimos:

```text
http://localhost:8501
```

Una petición de prueba podría ser:

```text
Busca productos de tecnología con su precio y enlace.
```

Si dejamos la URL vacía, el modelo puede proponer una URL inicial o una búsqueda razonable.

---

## Problemas encontrados

Durante el desarrollo aparecieron varios problemas típicos.

### 1. Demasiados pasos manuales

Al principio, cada fase se ejecutaba con un botón distinto. Esto era útil para depurar, pero malo para una demo.

Solución:

Convertir el flujo en un único botón:

```text
Ejecutar agente completo
```

Así la app ejecuta todas las fases de forma automática.

### 2. Exceso de ruido en el HTML

Las páginas web reales tienen mucho código que no aporta valor a la extracción:

- Scripts.
- Estilos.
- Menús.
- Footers.
- Publicidad.
- Botones sociales.

Solución:

Limpiar el contenido y trabajar con Markdown destilado.

### 3. Dependencia de esquemas fijos

Un error habitual es crear un modelo Pydantic fijo para una sola extracción.

Eso funciona para un caso, pero no para un agente genérico.

Solución:

Generar el esquema de extracción desde la petición del usuario.

### 4. Posibles fallos de credenciales

Tanto Azure OpenAI como Telegram dependen de variables de entorno.

Solución:

Validar credenciales y mostrar errores controlados, sin romper la aplicación completa.

---

## Recomendaciones

Si quieres construir algo parecido, recomiendo:

- Empezar con una web sencilla.
- Separar cada fase en un módulo.
- No guardar claves en el código.
- Evitar depender de selectores CSS siempre que sea posible.
- Validar campos obligatorios.
- Marcar datos ausentes como `"No disponible"` o `null`.
- Añadir logs o mensajes de estado en la interfaz.
- No prometer que funcionará con cualquier web.

También es importante recordar que el web scraping debe hacerse con responsabilidad:

- Respetar términos de uso.
- No saturar servidores.
- No extraer datos personales sin permiso.
- No intentar saltarse protecciones sensibles.
- Supervisar los resultados si se van a usar para decisiones importantes.

---

## Posibles mejoras

Algunas ideas para continuar el proyecto:

- Exportar resultados a CSV o Excel.
- Guardar historiales de ejecuciones.
- Añadir comparación entre varias webs.
- Programar ejecuciones automáticas.
- Añadir un panel de validación manual.
- Integrar más canales de alerta, como correo o Slack.
- Añadir tests para cada fase.

---

## Conclusión

El web scraping tradicional sigue siendo útil, pero la combinación con modelos de lenguaje abre una forma más flexible de trabajar.

En lugar de escribir reglas rígidas para cada página, podemos construir un flujo donde el usuario expresa una necesidad, el sistema interpreta el objetivo, navega, limpia la web y devuelve datos estructurados.

La clave no está en que la IA haga magia. La clave está en dividir el problema en fases claras:

```text
Entender → Navegar → Limpiar → Extraer → Entregar
```

Con esta arquitectura, el scraping deja de ser solo un script y se acerca más a un agente capaz de completar una tarea digital.

---

## Datos finales para WordPress

Autor/a: **Adnan Hamidoun El Habti**

LinkedIn: **[Tu URL de LinkedIn]**

Código / recursos utilizados / otros datos de interés: **[Enlace a tu repositorio de GitHub]**

Vídeo relacionado: **[Enlace al vídeo de YouTube]**

---

## Recordatorio antes de publicar

- Guardar la entrada como **Borrador**.
- Usar el mismo título en WordPress, Office 365 y YouTube.
- Añadir categorías.
- Añadir etiquetas.
- Añadir palabra clave SEO.
- Copiar el enlace permanente del post en el Excel de seguimiento.
- No mostrar claves privadas ni capturas con datos sensibles.
