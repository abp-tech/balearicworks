# Balearic Works — propuesta multipágina

Esta rama traslada el diseño aprobado de Figma a una web estática responsive. La implementación nueva está en `src/`, `content/articles/` y `assets/web/`. Los archivos de la landing publicada en la raíz permanecen intactos.

## Revisar sin publicar

```sh
python3 scripts/build_site.py
python3 scripts/check_preview.py
python3 -m http.server 8790 --bind 127.0.0.1 --directory preview
```

Abrir http://127.0.0.1:8790/revision.html. El visor permite seleccionar página y comparar escritorio (1440), tablet (768) y móvil (390). No requiere instalar paquetes ni ejecutar una compilación de JavaScript.

El generador produce únicamente `preview/`, excluida de Git. No modifica la raíz, `CNAME`, la rama `main` ni la configuración de GitHub Pages. No hay despliegue automático en esta propuesta.

La previsualización lleva `noindex, nofollow` y `robots.txt` cerrado. El formulario solo valida: **no envía solicitudes**. Los estados de confirmación y error se pueden revisar desde el visor.

## Diseño y contenido

- Fuente de diseño: archivo Figma `CQHv1WfVxYL112z4N2g696`, versión de cierre `2433613077570009077`.
- Inicio, Servicios, cuatro servicios, Empresa, Contacto, listado y dos detalles de artículo; estados auxiliares y páginas legales.
- Fondo arena en servicios, fuente Figtree local, imágenes aprobadas con sus encuadres de escritorio y móvil.
- HTML semántico por URL, breadcrumbs y navegación compartida. Sin framework, analítica, mapas incrustados ni servicios externos durante la carga.
- Imágenes WebP responsive; carga diferida bajo el primer bloque. Los originales grandes y referencias temporales de Figma no forman parte del código distribuido.
- `src/design.json` conserva el contenido y las propiedades necesarias de los nodos de Figma; `scripts/build_site.py` genera el HTML. `src/site.css` y `src/site.js` contienen presentación e interacción compartidas.

## Antes de autorizar un despliegue

Revisar visualmente esta propuesta; cerrar los borradores editoriales y validar los textos legales. Las páginas legales conservan el contenido existente adaptado al nuevo estilo. Después se debe preparar expresamente el envío real del formulario y una compilación de publicación con indexación y sitemap. Esta rama no realiza ese paso.

Ver `docs/REVISION.md` para el alcance de las comprobaciones.
