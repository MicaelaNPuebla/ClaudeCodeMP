# Avión 3D

`avion.webm`: avión con los colores de la marca que viene de frente y termina tapando toda la pantalla (1080 × 1920, 48 cuadros a 30 fps, fondo transparente). Sirve de transición: en el último cuadro se corta a la escena siguiente.

El modelo y el movimiento están en `avion.js` (three.js). Para regenerarlo: `npm i three esbuild playwright` y `node armar.js avion.webm`. Con `node armar.js prueba.png 10,30,47` salen cuadros sueltos.
