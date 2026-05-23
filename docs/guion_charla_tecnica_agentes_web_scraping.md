# Guion de charla técnica: Agentes de IA para web scraping inteligente

> Documento de referencia para presentar la nueva demo del proyecto.  
> Enfoque: explicar un sistema que entiende una petición, navega la web, estructura datos y manda alertas en tiempo real.

---

## Idea central

Antes, el web scraping era escribir scripts frágiles para una web concreta.  
Ahora podemos construir un agente que recibe una petición en español, decide dónde empezar, abre un navegador real, limpia la web, extrae datos en JSON y envía una alerta al móvil.

Frase para memorizar:

> Un scraper copia una página. Un agente completa una misión.

---

## Título recomendado

**Agentes web: cuando la IA deja de responder y empieza a trabajar**

Subtítulo:

**De una frase en español a una alerta en el móvil, pasando por navegador real, Crawl4AI y Azure GPT-4o.**

Otras opciones:

- **Web scraping con agentes: del HTML roto al JSON útil**
- **La web como herramienta para la IA**
- **De copiar datos a delegar misiones**
- **Agentes que navegan, extraen y avisan**

---

## Apertura

> Antes de meternos en la demo, recordad una idea básica de nuestro famoso rol: una IA sin datos no sirve para nada.

> Podemos tener el mejor modelo, el prompt más bonito y la arquitectura más moderna, pero si no tenemos datos útiles, no hay inteligencia que aplicar.

Pausa.

> Una de nuestras maneras de conseguir esos datos es el web scraping: extraer información de páginas web y convertirla en algo que podamos usar.

Conexión con el día a día:

> Por eso tener nociones básicas y entender los conceptos de web scraping es clave para nuestro trabajo. No porque vayamos a picar scrapers todo el día, sino porque necesitamos saber de dónde salen los datos, qué límites tienen y cómo automatizar su extracción.

Remate para enganchar con la demo:

> Y hoy no vamos a ver solo un script que copia HTML. Vamos a ver un agente que entiende una misión, navega, extrae datos y los entrega.

---

## El problema real

La web tiene información, pero no suele entregarla como datos limpios.

Problemas típicos:

- HTML lleno de ruido.
- JavaScript que carga el contenido tarde.
- Popups de cookies.
- Banners y publicidad.
- Cambios de diseño que rompen selectores.
- Datos mezclados con navegación, estilos y scripts.
- Falta de APIs públicas.

Frase útil:

> La web está pensada para humanos, no para pipelines de datos.

---

## Qué es web scraping

Web scraping es extraer información de páginas web y convertirla en datos reutilizables.

Dicho en el lenguaje de nuestro rol:

> Es una forma de fabricar materia prima para sistemas de IA, automatizaciones, análisis y productos de datos.

Ejemplos:

- Productos y precios.
- Titulares y enlaces.
- Ofertas de empleo.
- Fechas de eventos.
- Resultados deportivos.
- Alertas de disponibilidad.
- Datasets para análisis.

La diferencia importante:

- Una web muestra información.
- Un JSON entrega datos.

---

## Por qué el scraping clásico se queda corto

El scraping clásico funciona bien si la web es simple y estable:

```python
soup.find("div", class_="price")
```

El problema es que la web moderna no es estable:

- Si cambia una clase CSS, el script falla.
- Si el contenido llega por JavaScript, `requests.get()` no lo ve.
- Si aparece un popup, bloquea la lectura.
- Si hay Shadow DOM, parte del contenido queda oculto.
- Si hay anti-bot, una petición simple canta demasiado.

Frase:

> El scraping clásico sigue instrucciones. El agente interpreta una situación.

---

## La nueva arquitectura del proyecto

La demo queda dividida en 4 fases, cada una con una responsabilidad clara.

### Fase 1: El Cerebro

El usuario escribe:

> “Quiero ver los precios de juegos de PS5 en Game”

Puede dejar la URL vacía.

Azure GPT-4o actúa como compilador de intenciones:

- Entiende qué quiere el usuario.
- Decide una URL inicial si no se proporciona.
- Define qué campos hay que extraer.
- Genera un contrato semántico.
- No usa CSS, XPath ni selectores rígidos.

Valor para el tribunal:

> El sistema no depende del diseño visual de una web concreta. Depende del significado de la misión.

---

### Fase 2: El Músculo

Crawl4AI abre un navegador real y prepara el contenido.

Tecnologías clave:

- Navegador Chromium controlado.
- Modo undetected/Patchright cuando está activado.
- Renderizado de JavaScript.
- Limpieza de cookies y overlays.
- Aplanado de Shadow DOM.
- Eliminación de scripts, estilos, publicidad y ruido.
- Conversión a Markdown limpio.

Frase:

> La Fase 2 no busca entender el negocio. Busca atravesar la web real y traer contenido legible.

---

### Fase 3: El Extractor

La Fase 3 aplica el contrato de la Fase 1 sobre el Markdown de la Fase 2.

Aquí entra `LLMExtractionStrategy` de Crawl4AI:

- Recibe el Markdown destilado.
- Recibe el schema dinámico.
- Recibe la instrucción semántica.
- Devuelve JSON con `items`.

Lo importante:

> No hay un modelo Pydantic fijo para productos, noticias o partidos. El schema se genera dinámicamente desde la petición.

Ejemplo de salida:

```json
{
  "items": [
    {
      "nombre": "Producto ejemplo",
      "precio": "49,99 €",
      "url": "https://..."
    }
  ]
}
```

---

### Fase 4: La Alerta

El JSON no se queda en pantalla. Puede convertirse en una notificación en tiempo real.

La app genera un reporte Markdown para Telegram:

- Título del contrato.
- Emoji del contrato.
- URL de origen.
- Hasta 5 elementos.
- Campos dinámicos, sin saber de antemano si son precios, noticias o partidos.

Valor para la demo:

> La IA no solo extrae datos. Cierra el ciclo y entrega el resultado donde el usuario lo necesita.

---

## Narrativa técnica de la demo

La demo debe contarse como una cadena:

> Prompt en español -> Contrato semántico -> Navegador real -> Markdown limpio -> JSON dinámico -> Alerta móvil

No venderlo como magia.

Venderlo como ingeniería:

- Cada fase tiene una responsabilidad.
- Cada fase reduce incertidumbre.
- Cada fase entrega un artefacto claro a la siguiente.

---

## Guion hablado minuto a minuto

### Minuto 0-1: Gancho

> Todos hemos copiado información de una web a mano. El problema no es copiar una vez. El problema es repetirlo, estructurarlo y actualizarlo.

> Hoy enseño una versión más interesante del scraping: un agente que entiende una misión y ejecuta un pipeline completo.

### Minuto 1-3: Problema

> La web no es una base de datos. Es una interfaz visual llena de botones, popups, JavaScript y ruido.

> Por eso muchos scrapers se rompen: no fallan porque estén mal hechos, fallan porque la web cambia.

### Minuto 3-5: Cambio de enfoque

> En vez de programar selectores para una web, hacemos que un modelo compile la intención.

> No le decimos “busca la clase price”. Le decimos “encuentra productos y precios”.

### Minuto 5-7: Arquitectura

Explicar las 4 fases:

1. Cerebro: entiende y crea contrato.
2. Músculo: navega y limpia.
3. Extractor: estructura.
4. Alerta: entrega.

Frase:

> Cada fase convierte algo confuso en algo más útil.

### Minuto 7-12: Demo

Mostrar la app Streamlit.

Decir:

> Solo voy a escribir una misión. La URL es opcional.

Mientras corre:

- En Fase 1: “Aquí se decide qué buscar y con qué campos.”
- En Fase 2: “Aquí se abre navegador real y se limpia la web.”
- En Fase 3: “Aquí aparece el JSON, ya listo para otra app.”
- En Fase 4: “Aquí el resultado sale de la pantalla y llega al móvil.”

### Minuto 12-14: Qué aporta frente al proyecto anterior

Antes:

- Había que preparar más cosas a mano.
- La lógica era más rígida.
- La demo era menos visual.
- El resultado se quedaba más cerca del crawler.

Ahora:

- Entrada en lenguaje natural.
- URL opcional.
- Pipeline automático.
- Contrato dinámico.
- JSON final.
- Notificación móvil.

Frase:

> Pasamos de enseñar una herramienta a enseñar un sistema.

### Minuto 14-16: Límites y ética

> Esto no significa que podamos automatizar cualquier cosa sin cuidado.

Límites:

- Captchas.
- Bloqueos.
- Fuentes malas.
- Datos incompletos.
- Coste de tokens.
- Términos de uso.
- Privacidad.

Frase:

> Que una cosa sea técnicamente posible no significa que sea correcta.

### Minuto 16-18: Impacto

Aplicaciones:

- Monitorización de precios.
- Alertas de noticias.
- Comparación de productos.
- Seguimiento de convocatorias.
- Periodismo de datos.
- Inteligencia de mercado.
- Automatización de tareas repetitivas.

### Minuto 18-20: Cierre

> Empezamos con web scraping, que suena a sacar texto de páginas.

> Pero lo que hemos construido es más grande: un agente que convierte una intención humana en una acción digital completa.

Última frase:

> La próxima evolución de la IA no será solo responder mejor. Será saber usar la web para conseguir cosas.

---

## Estructura recomendada de diapositivas

### Slide 1: Portada

**Agentes web: cuando la IA deja de responder y empieza a trabajar**

### Slide 2: La web no entrega datos

Mostrar la diferencia:

- Página visual.
- JSON reutilizable.

### Slide 3: Evolución

Objetivo: dar contexto antes de presentar agentes o nuestra demo.

No contarlo como fechas sueltas, sino como una evolución de problemas:

- Años 80, screen scraping: cuando no hay API, se lee una interfaz humana.
- 1993, crawlers: la web crece y necesitamos recorrer enlaces automáticamente.
- 2000s, HTML parsing: aparecen herramientas para convertir etiquetas y clases en datos.
- 2010s, navegadores automatizados: JavaScript obliga a renderizar páginas como un usuario real.
- 2024+, IA aplicada al scraping: los modelos ayudan a entender contenido, contexto y significado.

Frase para decir:

> No hemos tirado lo anterior. Lo hemos apilado. Cada mejora aparece porque la técnica anterior se queda corta.

### Slide 4: Avances y límites

No hablar todavía de nuestra app. Esta diapositiva sirve para explicar la lógica de evolución del scraping:

> El scraping avanza porque cada técnica arregla un problema, pero deja una limitación nueva.

Explicar la tabla como cadena de mejoras:

- Screen scraping permite leer pantallas, pero es frágil y depende de la interfaz.
- Crawlers permiten recorrer la web, pero no entienden datos concretos.
- HTML parsing convierte etiquetas en datos, pero se rompe con cambios de diseño.
- Navegadores automatizados ejecutan JavaScript, pero siguen necesitando guiones y selectores.
- IA aplicada al scraping entiende mejor texto y contexto, pero necesita control y validación.

Frase:

> La historia del scraping no es una herramienta ganadora. Es una cadena de mejoras para compensar límites anteriores.

### Slide 5: ¿Qué pasa si lo combinas todo?

Esta es la diapositiva puente.

Idea:

> Si juntas crawling, navegador real, JavaScript, limpieza HTML, extracción estructurada y LLMs, lo que sale ya no parece un scraper clásico. Sale un agente de scraping.

Explicarlo así:

- Crawling aporta descubrimiento.
- Navegador real aporta acceso a webs modernas.
- JavaScript renderizado aporta contenido real.
- Limpieza HTML reduce ruido.
- Extracción JSON aporta estructura.
- LLMs aportan interpretación del objetivo.

Frase:

> La clave no es que una pieza sea mágica. La clave es orquestarlas para pasar de instrucciones a objetivos.

### Slide 6: Entran los LLM/VLM

Objetivo: explicar por qué cambia el paradigma.

Decir:

> Hasta aquí las herramientas sabían descargar, recorrer, renderizar y parsear. Pero seguían siendo bastante literales. Si les decías un selector mal, fallaban. Si la página cambiaba, fallaban.

Explicar diferencia:

- LLM: modelo de lenguaje. Entiende instrucciones, texto, contexto y puede generar una salida estructurada.
- VLM: modelo visión-lenguaje. Además de texto, puede interpretar una captura de pantalla.

Flujo:

1. El navegador hace una captura y recoge texto visible.
2. El VLM interpreta elementos visuales: botones, popups, tarjetas, precios, menús.
3. El modelo decide una acción razonable.
4. Una herramienta traduce esa decisión a una acción real: click, scroll, escribir, volver, extraer.

Idea importante:

> Ya no depende de que el botón se llame `.btn-274`. Si visualmente sigue siendo “Aceptar cookies”, el modelo puede entenderlo aunque cambie la clase o la posición.

Límite:

> Esto no significa que sea infalible. Necesita contexto claro, buenas instrucciones y validación. Pero cambia la unidad de trabajo: pasamos de selectores a significado.

### Slide 7: Cómo implementarlo

Objetivo: explicar las opciones antes de enseñar nuestra arquitectura.

Dos caminos:

1. Hacerlo a cero:
   - Playwright o Selenium para navegador.
   - Código propio para cookies, waits, scrolls, retries.
   - Limpieza HTML propia.
   - Prompts, validación, logs y control de errores.
   - Ventaja: máximo control.
   - Problema: mucho tiempo y mucho mantenimiento.

2. Usar algo ya hecho:
   - Un framework o librería especializada.
   - Puede traer navegación, limpieza, extracción o conexión con LLMs.
   - Ventaja: menos código propio y menos mantenimiento.
   - Problema: menos control interno que hacerlo desde cero.

Frase:

> La decisión no es solo técnica: depende de cuánto control necesitas, cuánto tiempo tienes y cuánto caos esperas en la web.

### Slide 8: Nuestra elección: Crawl4AI

Después de explicar que hay dos caminos, decir:

> Para esta demo elegimos el camino de usar algo ya hecho. En concreto, Crawl4AI.

Explicar qué es:

> Crawl4AI es una librería orientada a crawling y scraping moderno, pensada para preparar contenido web para modelos de lenguaje.

Qué nos aporta:

- Puede abrir páginas con navegador real.
- Renderiza contenido dinámico con JavaScript.
- Limpia ruido de la página.
- Convierte HTML grande en Markdown útil para LLMs.
- Permite estrategias de extracción estructurada.

Por qué encaja:

> Nosotros no queremos invertir la charla en construir desde cero cookies, waits, limpieza HTML y extracción. Queremos enseñar el flujo inteligente completo. Crawl4AI nos da una base para centrarnos en eso.

### Slide 9: El reto

Aquí empieza la parte más de juego.

Decir:

> Ahora que ya entendemos el problema y la herramienta, vamos a hacer una prueba de iniciación: intentar extraer datos de tres tipos de páginas que normalmente dan guerra.

La idea es no venderlo como página perfecta:

- No buscamos una tabla limpia preparada para nosotros.
- Buscamos popups, JavaScript, ruido, tarjetas, campos ausentes.
- Queremos ver si el sistema convierte eso en JSON útil.

### Slide 10: Los 3 jefes finales

Presentarlos como tres problemas típicos:

1. Tienda online:
   - Productos.
   - Precios.
   - Disponibilidad.
   - Problemas: tarjetas, promociones, popups.

2. Noticias o contenido:
   - Titulares.
   - Enlaces.
   - Resumen.
   - Problemas: publicidad, menús, texto largo.

3. Datos semi-estructurados:
   - Fechas.
   - Resultados.
   - Campos concretos.
   - Problemas: formatos raros, datos ausentes, validación.

Frase:

> Si el agente sobrevive a tarjetas, ruido y datos incompletos, ya no estamos enseñando un parser: estamos enseñando criterio.

### Slide 11: Reglas del juego

Lo que debe demostrar:

- Entender la petición.
- Navegar la web real.
- Destilar contenido.
- Estructurar JSON.
- No inventar si falta un campo.

### Slide 12: Demo

Vídeo o ejecución en vivo.

---

## Frases memorables

- “Un scraper copia una página. Un agente completa una misión.”
- “La web muestra información, pero no entrega datos.”
- “Copiar y pegar escala fatal.”
- “No le damos selectores. Le damos objetivos.”
- “Cada fase convierte ruido en estructura.”
- “La URL ya no es obligatoria: la intención manda.”
- “El navegador trae realidad; el LLM pone significado.”
- “El JSON es el punto donde una web se vuelve programable.”
- “La alerta móvil convierte extracción en acción.”
- “La IA útil no solo habla: opera herramientas.”

---

## Preguntas para la clase

1. ¿Qué web os gustaría convertir en una tabla automáticamente?
2. ¿Qué dato os gustaría vigilar y recibir en el móvil?
3. ¿Dónde está el límite entre automatización útil y abuso?
4. ¿Qué pasa si la fuente es incorrecta?
5. ¿Preferís una IA que responda o una IA que complete tareas?
6. ¿Qué trabajo repetitivo de internet delegaríais?

---

## Riesgos y ética

Puntos a dejar claros:

- Respetar términos de uso.
- No saturar servidores.
- No extraer datos personales sin permiso.
- No saltarse protecciones sensibles.
- No resolver captchas de forma agresiva.
- Marcar datos ausentes como “No disponible”.
- Supervisar resultados importantes.

Frase:

> La responsabilidad no desaparece porque haya un agente en medio.

---

## Checklist antes de presentar

### Técnico

- Revisar `.env` sin enseñar claves.
- Probar Streamlit en `http://localhost:8501`.
- Tener una petición corta preparada.
- Tener una URL alternativa por si una web falla.
- Probar Telegram o desactivar el toggle si no hay credenciales.
- Tener `demo.mp4` como plan B.

### Narrativo

- No empezar por el código.
- Explicar primero el problema humano.
- Nombrar cada fase cuando aparezca en pantalla.
- Repetir que no usamos selectores rígidos.
- Mostrar el JSON final como victoria técnica.
- Cerrar con impacto, límites y ética.

### Evitar

- Prometer que funciona con cualquier web.
- Enseñar claves o logs sensibles.
- Venderlo como magia.
- Entrar demasiado pronto en librerías.
- Abrir demasiadas pestañas durante la demo.

---

## Resumen final

El proyecto ha evolucionado de una prueba de Crawl4AI a una aplicación completa de agentes:

1. El usuario escribe una misión.
2. Azure GPT-4o la convierte en contrato.
3. Crawl4AI navega y limpia la web.
4. El extractor genera JSON dinámico.
5. Telegram envía una alerta móvil.

La idea importante:

> El futuro de la IA no es solo conversar con ella. Es darle herramientas, objetivos y límites para que trabaje dentro del mundo digital.
