# Balearic Works

Web multipágina estática publicada en https://balearicworks.es desde GitHub Pages: rama `main`, carpeta raíz. Los archivos HTML de la raíz y de cada ruta son la salida de publicación; las fuentes están en `src/`, `content/articles/` y `scripts/`.

## Revisar sin publicar

```sh
python3 scripts/build_site.py
python3 scripts/check_preview.py
python3 -m http.server 8790 --bind 127.0.0.1 --directory preview
```

Abrir http://127.0.0.1:8790/revision.html. Selector de páginas y vistas a 1440, 768 y 390 px. La previsualización no permite indexación ni envíos de formulario. No requiere instalar paquetes.

## Preparar una publicación

```sh
python3 scripts/build_site.py --production
python3 scripts/check_preview.py --production
```

Esto genera `_site/` sin modificar por sí solo la raíz ni desplegar. La salida de producción incluye páginas indexables, sitemap, robots, CNAME y .nojekyll. El formulario utiliza la configuración de Web3Forms existente, guardada en `src/form-settings.json`; su access key es un identificador público de cliente, no una credencial de administración.

Solo tras autorizar una publicación se copian los archivos de `_site/` a la raíz del repositorio y se fusiona el cambio en `main`. GitHub Pages despliega esa raíz. No copiar `preview/` a producción. Los directorios de generación están excluidos de Git.

## Diseño y contenido

Diseño aprobado de Figma: archivo `CQHv1WfVxYL112z4N2g696`, cierre `2433613077570009077`. Inicio, Servicios, cuatro detalles, Empresa, Contacto, Artículos, dos guías y estados auxiliares. Imágenes WebP responsive con los encuadres aprobados, Figtree local y navegación semántica. Sin framework, analítica, mapas incrustados ni servicios externos durante la carga.

El formulario solo se conecta a Web3Forms al enviarlo. Nombre, servicio, municipio, mensaje y consentimiento son obligatorios; teléfono o correo como mínimo. Los errores conservan los datos en pantalla. El servicio de destino y las notificaciones mantienen la configuración de la landing anterior.

Los textos legales se mantienen como fuentes separadas en `src/legal/` para evitar reimportar la salida ya generada. La política de cookies describe esta versión sin analítica. Los dos artículos aprobados para esta publicación están marcados como publicados; la tercera tarjeta indica claramente que su contenido está en preparación.

Ver `docs/PUBLICACION.md` para comprobaciones y recuperación de la landing anterior.

## Rendimiento y SEO

La optimización conserva el diseño aprobado. Metadatos editoriales en `src/seo.json`, datos estructurados en `scripts/site_metadata.py` y fuentes AVIF alternativas en `src/images.json`. `scripts/prepare_avif.py` es un paso opcional de desarrollo que necesita los originales y Pillow; la compilación normal sigue usando solo Python estándar. Los WebP originales permanecen como alternativa de compatibilidad. Ver `docs/RENDIMIENTO-SEO.md`.
