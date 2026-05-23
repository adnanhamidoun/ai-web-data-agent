# Agente de IA para web scraping con Crawl4AI

Aplicación demo para extraer datos de páginas web usando una combinación de **Streamlit**, **Azure OpenAI**, **Crawl4AI** y extracción estructurada con LLMs.

La idea principal es evitar scrapers rígidos basados únicamente en CSS/XPath. El usuario escribe una petición en lenguaje natural, el sistema la convierte en un contrato semántico, navega la web, limpia el contenido y devuelve JSON reutilizable.

## Qué resuelve

El scraping tradicional suele romperse cuando:

- cambia una clase CSS;
- una página carga contenido con JavaScript;
- aparecen popups o banners de cookies;
- hay demasiado HTML, scripts, estilos y ruido visual;
- cada web exige reglas específicas.

Este proyecto explora un enfoque más flexible:

```text
Petición en español
        ↓
Contrato semántico
        ↓
Navegación y limpieza con Crawl4AI
        ↓
Markdown limpio
        ↓
JSON estructurado con LLM
        ↓
Interfaz Streamlit / alerta opcional
```

## Funcionalidades

- Entrada en lenguaje natural.
- URL opcional: si el usuario no la indica, el modelo puede proponer un punto de partida.
- Navegación con Crawl4AI.
- Limpieza de HTML y destilación a Markdown.
- Extracción JSON con schema dinámico.
- Interfaz Streamlit.
- Notificación opcional por Telegram.
- Presentaciones HTML y documentación para demo/videotutorial.

## Estructura

```text
app/
  streamlit_app.py       App principal de Streamlit
  index.html             Presentación técnica HTML
  video_pitch.html       Mini-presentación para videotutorial
  styles.css
  video_pitch.css
  main.js
  assets/
    img/                 Imágenes ligeras usadas en presentaciones
    video/               Carpeta para vídeos locales no versionados

src/agent_demo/
  config.py              Carga configuración desde .env
  intent_compiler.py     Fase 1: petición -> contrato semántico
  navigation.py          Fase 2: navegación, limpieza y Markdown
  extractor.py           Fase 3: Markdown + contrato -> JSON
  notifier.py            Fase 4: alerta opcional por Telegram
  crawler.py             Código de demo original / compatibilidad
  cli.py                 Entrada CLI
  schemas.py             Modelos auxiliares

scripts/
  run_laliga_demo.py     Script auxiliar de demo

docs/
  guion_charla_tecnica_agentes_web_scraping.md
  guion_video_5_minutos.md
  post_wordpress_agente_web_scraping_ia.md

test_bicho.py            Wrapper compatible con el archivo inicial
requirements.txt
.env.example
```

## Requisitos

- Python 3.10 o superior.
- Cuenta/recurso de Azure OpenAI.
- Un deployment compatible, por ejemplo `gpt-4o`.
- Opcional: bot de Telegram si quieres probar alertas móviles.

## Instalación

Clona el repositorio:

```powershell
git clone <URL_DEL_REPOSITORIO>
cd <CARPETA_DEL_REPOSITORIO>
```

Crea y activa un entorno virtual:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Instala dependencias:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Si el navegador de Playwright/Patchright no está instalado en tu equipo, instala Chromium:

```powershell
python -m playwright install chromium
```

## Configuración

Copia la plantilla de entorno:

```powershell
Copy-Item .env.example .env
```

Rellena `.env` con tus valores reales:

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

Notas:

- `.env` está ignorado por Git y no debe subirse.
- `.env.example` sí se sube porque no contiene secretos.
- Telegram es opcional. Si faltan sus credenciales, la app muestra un aviso controlado.

## Ejecutar la app

```powershell
streamlit run app/streamlit_app.py
```

O con el Python del entorno virtual:

```powershell
.\venv\Scripts\streamlit.exe run app\streamlit_app.py
```

Después abre:

```text
http://localhost:8501
```

## Uso básico

1. Escribe una URL inicial o déjala vacía.
2. Escribe una petición en español.
3. Pulsa `Ejecutar agente completo`.
4. Revisa:
   - contrato semántico;
   - navegación y Markdown;
   - JSON estructurado;
   - alerta Telegram si está activada y configurada.

Ejemplo de petición:

```text
Busca productos de tecnología con nombre, precio, disponibilidad y enlace.
```

## Presentaciones

Este repositorio incluye presentaciones HTML para apoyar la charla y el videotutorial:

- `app/index.html`: presentación técnica larga.
- `app/video_pitch.html`: mini-presentación comercial para vídeo corto.

Puedes servirlas con:

```powershell
python -m http.server 8000 -d app
```

Y abrir:

```text
http://localhost:8000
```

Los vídeos `.mp4` no se versionan por tamaño. Si quieres usarlos localmente, colócalos en:

```text
app/assets/video/
```

## Seguridad

Antes de subir a GitHub:

- No subas `.env`.
- No subas vídeos pesados si no son necesarios.
- No subas `venv/`.
- No subas zips o exports temporales.
- Revisa que no haya claves en capturas, logs o documentación.

El `.gitignore` ya cubre estos casos habituales.

## Limitaciones

Este proyecto es una demo educativa. No garantiza funcionar con cualquier página web.

Casos que pueden requerir ajustes:

- captchas;
- bloqueos anti-bot avanzados;
- webs que cambian mucho;
- contenido protegido;
- datos no visibles públicamente;
- límites de coste o tokens del modelo.

Usa scraping de forma responsable, respetando términos de uso, privacidad y carga sobre servidores.

## Autor

Adnan Hamidoun El Habti  
Máster de Inteligencia Artificial y Big Data · Tajamar Tech
