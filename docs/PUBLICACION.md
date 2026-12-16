# Publicación autorizada · 16 diciembre 2026

El usuario aprobó la web y autorizó sustituir la landing de balearicworks.es por esta versión multipágina. El cambio se prepara en `feat/figma-web-preview`, PR #2, y se publica al fusionarlo en main. No se modifica DNS ni la configuración de GitHub Pages.

## Verificación previa

- 17 archivos HTML de publicación y 940 referencias locales validados; sitemap con 14 URL indexables. Confirmación, error y 404 permanecen fuera del índice.
- 11 páginas principales revisadas en cinco anchos: 320, 390, 768, 1024 y 1440 px, sin desbordamientos ni errores JavaScript.
- Formulario probado con solicitudes interceptadas: teléfono como único contacto, correo como único contacto, error HTTP, respuesta sin confirmación y éxito. Conserva los valores al fallar, registra el consentimiento y solo muestra confirmación ante success=true. No se envían correos reales de prueba.
- El formulario de producción reutiliza la configuración de envío anterior. La previsualización mantiene los envíos desactivados.
- Sin peticiones a servicios externos durante la carga normal. La política de cookies refleja la ausencia de analítica; no se cambia la identificación legal.
- El enlace «Site by Digitall» apunta a https://www.digitallestudi.com/ en todas las páginas.
- La compilación de producción no contiene el visor local ni mensajes de previsualización.

## Recuperación

La landing previa está conservada íntegramente en el commit `7203a759e7743e20815ccd5b1cd0337f20c0afe6`. En caso de incidencia, revertir el commit de fusión de esta publicación restaura los archivos anteriores. No se eliminan ni alteran los correos ni las configuraciones del proveedor del formulario.

## Alcance de las pruebas

Las pruebas de envío se simulan para no generar solicitudes falsas. No acreditan la entrega en el buzón del destinatario. No se declara una medición de emisiones ni una puntuación Lighthouse de producción.
