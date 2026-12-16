# Rendimiento y SEO · 16 diciembre 2026

## Medición de referencia

PageSpeed Insights devolvió HTTP 429 tanto en la interfaz web como en la API (cuota de Google agotada). No se atribuyen puntuaciones ni datos de usuarios reales a PageSpeed. Se ejecutó Lighthouse 13.8.0 sobre la web publicada, con los perfiles móvil y escritorio, cuatro categorías y limitación simulada de red/CPU.

| Perfil | Rendimiento | Accesibilidad | Buenas prácticas | SEO | LCP | TBT | CLS | Transferencia |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Móvil | 100 | 100 | 100 | 100 | 1,6 s | 0 ms | 0 | 391.674 bytes |
| Escritorio | 100 | 100 | 100 | 100 | 0,4 s | 0 ms | 0 | 334.750 bytes |

Son mediciones de laboratorio sobre Inicio; no acreditan Core Web Vitals de usuarios reales ni posiciones en Google. Los informes originales HTML/JSON se conservan como artefactos locales de la tarea.

## Correcciones

- AVIF alternativo desde los originales aprobados, sin recortar ni reemplazar los WebP de compatibilidad. Misma geometría y encuadres; solo se conservan familias con ahorro conjunto superior al 5%. Codificación calidad 60, speed 4. Las 55 variantes AVIF suman 4.090.074 bytes frente a 4.848.676 de sus equivalentes WebP (15,6% menos; esta suma no representa el peso de una visita).
- Atributos sizes ajustados a los anchos reales de las tarjetas, cabeceras, tablets y pantallas grandes. No se modifica CSS ni JavaScript del producto.
- Corregido el alt de la fotografía de reforma que describía un esquema antiguo. Descripciones específicas para fotos de capacidad.
- Títulos y descripciones particulares por página, sin duplicar la marca en Contacto ni introducir repeticiones forzadas. Los textos visibles permanecen iguales.
- Grafo JSON-LD con WebSite, WebPage, Service, Article y BreadcrumbList según el contenido real de cada URL. Autor y fechas proceden de los artículos aprobados, sin valoraciones ficticias ni datos inventados.
- Metadatos de imagen para compartir y nombre del sitio; canonicals, sitemap y exclusión de estados auxiliares se mantienen.

## Comprobaciones y límites

Se verifican todos los recursos locales, la coherencia de los datos estructurados y la adaptación de las 11 páginas principales en cinco anchos. Se comparan textos, geometría y encuadres con la versión publicada en escritorio y móvil. La medición final se repite sobre el dominio real tras desplegar.

GitHub Pages fija la caché HTTP en aproximadamente diez minutos. No se cambia de hosting ni se añaden archivos de configuración que Pages no pueda aplicar. Se conserva la hoja CSS pequeña y compartida: eliminar su bloqueo mediante duplicación o carga asíncrona podría empeorar el cambio entre páginas o producir saltos visuales.

Referencias: https://developer.chrome.com/docs/lighthouse/overview · https://developers.google.com/search/docs/appearance/structured-data/article · https://developers.google.com/search/docs/appearance/structured-data/breadcrumb
