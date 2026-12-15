# Artículos de Balearic Works

## Objetivo y arquitectura

Convertir conocimiento y publicaciones propias en visitas cualificadas y consultas sobre ejecución de obra en Mallorca. La sección informa; las secciones de servicios mantienen la intención comercial.

- Listado: `/articulos/`.
- Detalle: `/articulos/{tema}/`, una URL estable para cada contenido.
- Ruta visible: Inicio → Artículos → título del artículo.
- Acceso desde cabecera de escritorio, menú móvil, Inicio y footer.
- Cada detalle enlaza en su contenido al servicio relacionado y termina con una consulta a Contacto. El logo, las migas y un enlace final llevan a Inicio.
- La web publicada hoy es una landing: Servicios y Contacto son secciones reales de Inicio. Se han añadido anclas específicas para reformas, mantenimiento y locales. No se crean enlaces a páginas de servicio inexistentes. Cuando existan landings independientes, cambiar sus destinos en `SERVICES` dentro del generador.
- Sin categorías indexables, buscador ni filtros mientras haya pocos contenidos. Evita páginas vacías y controles innecesarios. Revisar la paginación cuando se superen unos 12 artículos.

## Dos borradores preparados

1. **Adecuación de locales y oficinas en Mallorca: del proyecto a la ejecución.** Ampliación de la publicación empresarial de LinkedIn del 11/12/2026, enlazada como origen. Aporta documentación inicial, coordinación y revisión. Su intención es informativa; no repite la landing como un anuncio largo.
2. **Cómo se ejecuta una reforma integral en Mallorca.** Basado en el texto vigente de la serie sobre ejecución, equipo propio, colaboradores y acabados. No se le atribuye una publicación en redes sin URL verificada. Sin fotografías no autorizadas ni casos propios inventados.

Los dos son borradores nuevos de web, pendientes de revisión técnica y editorial. Las fechas sociales no se reutilizan como fechas de publicación web. Autor corporativo: Balearic Works; no se inventa una persona ni un cargo.

## Distribución de temas

| Prioridad | Pregunta que resolver | Servicio que apoya | Material para ampliar |
|---|---|---|---|
| 1 | ¿Cómo se ejecuta una reforma integral? | Reformas integrales | Serie de ejecución y coordinación |
| 1 | ¿Qué preparar para adecuar un local u oficina? | Locales y oficinas | Publicación de LinkedIn del 11 de diciembre |
| 2 | ¿Qué documentación enviar para valorar una reforma? | Reformas integrales | Preguntas reales de consultas comerciales |
| 2 | ¿Cómo seguir una obra si no estás en Mallorca? | Reformas de viviendas y villas | Proceso confirmado de comunicación |
| 2 | ¿Cómo preparar las revisiones de una segunda residencia? | Mantenimiento | Checklist real del equipo, por validar |
| 3 | ¿Qué revisar en los remates antes de la entrega? | Reformas integrales | Criterios de ejecución y fotos autorizadas |

Son hipótesis editoriales, no palabras clave con volúmenes verificados. La consulta Semrush ES del 15/12/2026 no devolvió datos por falta de unidades API. No se asignan cifras ni promesas de ranking. Consultar dificultad, intención y resultados antes de priorizar el calendario definitivo. No crear versiones prácticamente iguales por municipio ni dos artículos para variantes de la misma consulta.

## De redes a contenido útil

1. Seleccionar una publicación aprobada y registrar su URL, fecha, tema y permisos de las imágenes.
2. Definir una pregunta principal y un lector: propietario, arquitecto, interiorista o gestor. Una misma pieza de Instagram y LinkedIn puede alimentar **un solo artículo**, evitando duplicidades.
3. Ampliar con información nueva: pasos, documentación, decisiones, exclusiones o checklist. No pegar el caption ni añadir palabras clave sin aportar contenido.
4. Verificar el alcance con el equipo: Balearic Works ejecuta y coordina; el arquitecto o interiorista define el proyecto. No inventar precios, plazos, licencias, resultados o testimonios.
5. Revisar y publicar en la web. Usar autor, fecha y actualización reales; mantener la URL si se mejora el artículo.
6. Añadir desde futuras publicaciones sociales un enlace al artículo. En Instagram, usar el enlace del perfil o de stories según disponibilidad. Las piezas ya publicadas no se editan automáticamente.
7. Registrar la URL publicada y un UTM por canal, por ejemplo `?utm_source=linkedin&utm_medium=organic_social&utm_campaign=articulos&utm_content=adecuacion-locales`. No se envían mensajes ni se publican piezas sociales desde este trabajo.

## Implementación y publicación

Contenido editable: `content/articles/*.json`. HTML estático generado con Python, sin dependencias:

```sh
python3 scripts/build_articles.py --preview
python3 -m http.server 8765 --directory preview
```

La previsualización contiene los borradores y lleva `noindex`; `preview/` está excluido de Git. Para publicar un artículo, revisar su contenido, marcar `reviewed: true`, cambiar `status` a `published`, introducir `datePublished` y `dateModified` en ISO 8601 reales y ejecutar:

```sh
python3 scripts/build_articles.py
```

El generador excluye borradores del HTML de producción y del sitemap, y rechaza artículos publicados sin revisión, autor o fechas válidas. El listado vacío lleva `noindex`. Al publicar el primero, el listado y el artículo entran en el sitemap con canonical propio. No se bloquea por robots una página cuyo `noindex` debe poder leerse.

Los detalles publicados incluyen `BlogPosting` y `BreadcrumbList`, con autor corporativo y datos visibles coherentes. No se añade una imagen estructurada inexistente ni fechas falsas. Artículos relacionados enlazan a otros contenidos disponibles. No se implementa una SPA ni contenido que dependa de JavaScript para ser leído.

Guías oficiales de referencia: [datos estructurados Article](https://developers.google.com/search/docs/appearance/structured-data/article) y [enlaces rastreables y descriptivos](https://developers.google.com/search/docs/crawling-indexing/links-crawlable). El marcado ayuda a interpretar el contenido; no garantiza resultados enriquecidos ni citas en buscadores IA.

## Rendimiento y medición

- Misma fuente local y CSS de la web. Cero JavaScript adicional para leer artículos, filtros o compartir. Sin feeds, vídeos automáticos, trackers nuevos ni imágenes decorativas obligatorias.
- Fotografía solo cuando añada evidencia y tenga permiso: WebP/AVIF, tamaños responsivos, dimensiones intrínsecas, carga diferida bajo el primer bloque. No trasladar carruseles de redes como imágenes llenas de texto.
- Se conserva el consentimiento GA4 actual. Eventos de clic `articulo_servicio` y `articulo_contacto`, con slug y ubicación, solo tras aceptar medición. No se envían datos de formularios en esos eventos.
- Revisar a 30/60/90 días: páginas indexadas, impresiones/clics/consultas no de marca por artículo, visitas de redes y contactos asistidos. Evaluar calidad de consultas, no solo visitas. Evitar objetivos de tráfico arbitrarios sin línea base.
- Registrar citas y referencias observables en ChatGPT, Gemini y Perplexity para consultas relevantes, con fecha y URL; no afirmar visibilidad por tener schema o un blog.

## Figma y alcance de esta entrega

Diseño en el archivo actual de Balearic Works, página Web actual: listado y detalle, escritorio y móvil. Integración en el repositorio `abp-tech/balearicworks` mediante propuesta de cambios; no se modifica la rama pública automáticamente mientras los artículos estén en revisión.

## Imágenes incorporadas

- Locales y oficinas: originales fotográficos de la publicación empresarial de LinkedIn del 11/12/2026, con portada del estado terminado y comparación antes/después dentro del artículo. La referencia es la publicación de origen; no se inventa el nombre ni la ficha de una obra.
- Reformas integrales: diagrama de coordinación reutilizado de la serie aprobada del 15/12/2026. Se identifica como recurso gráfico, sin sustituirlo por fotografías descartadas ni presentarlo como un caso ejecutado.
- Miniatura y portada comparten el recurso principal en escritorio y móvil. Cada imagen tiene descripción, dimensiones, procedencia y variantes locales. Los metadatos de los artículos publicados y las vistas de enlace utilizan su portada real.
- Fotografías WebP de 480, 768 y hasta 1280 px (máximo aproximado 66 KB por archivo); gráfico WebP sin pérdida de 1080 px (5 KB). Las miniaturas y las imágenes interiores se cargan de forma diferida, con tamaños ajustados al espacio disponible.
- El contenido guarda la procedencia en `image.source` / `gallery[].source`. Antes de reutilizar nuevas fotos de redes, comprobar su autorización; el hecho de estar en un perfil ajeno no concede permiso.
