# Personaje animado

Clips del personaje caminando, con fondo transparente (WebM VP9 con alfa, 1080 px de ancho, 30 fps). Se arman con las ilustraciones de `personaje/`, así que es siempre el mismo pan.

Entra por la derecha, camina 2,6 s, frena y actúa:

- `mira.webm` (6 s): mira hacia abajo y a la izquierda, y sonríe.
- `aprueba.webm` (6 s): pulgar arriba y guiño.
- `saluda.webm` (6 s): saluda con la mano.
- `sorpresa.webm` (5 s): se sorprende.
- `tres.webm` (6,5 s): guiño y tres dedos, con tres estrellas doradas sobre la mano, por los tres mundiales de Argentina.
- `viajero.webm` (6 s): llega con la valija rodando y el pasaporte en la mano.
- `bandera-ar.webm`, `bandera-ve.webm` y `bandera-us.webm` (6,5 s): entra con el mástil y la bandera flameando. El de Estados Unidos además saluda.

Los cuatro primeros miden 460 px de alto y los otros cinco, 560. El tamaño del personaje y la línea del piso (10 px arriba del borde inferior) son iguales en todos.

Para regenerar: `python3 animar.py mira mira.webm`. `python3 animar.py hoja hoja.png` arma una planilla de cuadros. Requiere `opencv-python-headless`, `numpy` y ffmpeg.
Los movimientos, el tamaño y el punto donde se detiene se cambian en `animar.py`.
