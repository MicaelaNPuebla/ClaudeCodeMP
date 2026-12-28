# Personaje animado

Clips del personaje caminando, con fondo transparente (WebM VP9 con alfa, 1080 × 460, 30 fps). Se arman con las ilustraciones de `personaje/`, así que es siempre el mismo pan.

Entra por la derecha, camina 2,6 s, frena y actúa:

- `mira.webm` (6 s): mira hacia abajo y a la izquierda, y sonríe.
- `aprueba.webm` (6 s): pulgar arriba y guiño.
- `saluda.webm` (6 s): saluda con la mano.
- `sorpresa.webm` (5 s): se sorprende.

Para regenerar: `python3 animar.py mira mira.webm`. `python3 animar.py hoja hoja.png` arma una planilla de cuadros. Requiere `opencv-python-headless`, `numpy` y ffmpeg.
Los movimientos, el tamaño y el punto donde se detiene se cambian en `animar.py`.
