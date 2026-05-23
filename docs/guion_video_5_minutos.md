# Guion para videotutorial de 5 minutos

Título recomendado: **Cómo scrapear mejor usando IA y LLMs**

## Estructura

- 0:00 - 0:20: Presentación.
- 0:20 - 3:00: Pitch del problema y la solución.
- 3:00 - 5:00: Demo.

---

## 0:00 - 0:20 · Inicio

Hola, soy **Adnan Hamidoun El Habti**.

Estoy cursando el **Máster de Inteligencia Artificial y Big Data en Tajamar Tech**.

En este vídeo voy a enseñar una forma distinta de hacer web scraping: usar un crawler junto con un LLM para depender menos de selectores frágiles.

---

## 0:20 - 0:55 · Dolor real

Si alguna vez has intentado scrapear una web con Selenium, seguramente te ha pasado esto:

lo preparas todo, encuentras el selector, funciona una vez... y cuando la página cambia un poco, el script deja de servir.

No es que Selenium sea malo. El problema es que muchas veces lo usamos como si la web fuera estable.

Y la web real no es estable: tiene popups, JavaScript, cookies, cambios de diseño y mucho ruido.

---

## 0:55 - 1:30 · Cambio de enfoque

El enfoque clásico suele ser:

> busca este selector, entra en esta etiqueta, coge este texto.

El enfoque que quiero enseñar es diferente:

> extrae productos con nombre, precio, disponibilidad y enlace.

Es decir, dejamos de trabajar solo con la posición exacta del dato y empezamos a trabajar con el significado de lo que queremos conseguir.

---

## 1:30 - 2:05 · Caso real

Imagina una tienda online que quiere vigilar precios de la competencia.

Con scraping clásico tendría que crear reglas para cada tienda, controlar popups, esperar JavaScript y arreglar el script cuando cambie el diseño.

Con un enfoque apoyado en LLMs, el usuario puede pedir algo más natural:

> quiero productos, precios, disponibilidad y enlace.

El sistema navega, limpia la página y devuelve datos estructurados.

---

## 2:05 - 2:40 · Solución

La solución que he construido funciona como un pequeño agente.

Primero entiende la petición del usuario.

Después usa Crawl4AI para abrir la web, renderizar JavaScript y limpiar el contenido.

Luego un LLM extrae los datos en JSON según los campos que se han pedido.

Y opcionalmente el resultado puede enviarse como alerta al móvil.

---

## 2:40 - 3:00 · Puente a demo

Lo importante de la demo es esto:

no voy a escribir XPath ni selectores CSS.

Voy a describir el objetivo en lenguaje natural y comprobar si el sistema devuelve datos reutilizables.

Vamos a verlo.

---

## 3:00 - 5:00 · Demo

Durante la demo:

1. Enseña la app Streamlit.
2. Escribe una petición en lenguaje natural.
3. Ejecuta el agente completo.
4. Muestra cómo aparece la intención.
5. Muestra el contenido procesado.
6. Enseña el JSON final.
7. Si aplica, enseña la notificación o explica que es opcional.

Frases útiles:

- Aquí no estoy escribiendo selectores.
- El sistema trabaja con el objetivo, no solo con la estructura HTML.
- Si mañana cambia una clase CSS, la idea sigue siendo la misma.
- El resultado importante es el JSON, porque ya puedo reutilizarlo.

---

## Cierre

Esta no es una solución perfecta para cualquier web, pero sí enseña una idea potente:

combinar crawling, limpieza de contenido y modelos de lenguaje puede hacer que el scraping sea más flexible y más mantenible.

Gracias por ver el vídeo.

---

## Descripción corta para Microsoft Stream / YouTube

Aprende una forma más flexible de hacer web scraping usando Crawl4AI y LLMs para extraer datos sin depender tanto de selectores CSS.
