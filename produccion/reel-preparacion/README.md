# Reel de preparación (video real acelerado)

Convierte un video largo en un reel vertical de 1080 × 1920, sin audio ni efectos. Es independiente de `plantillas/reel-30s/`.
Los videos originales no se suben al repo.

1. `python reel_preparacion.py cuadros VIDEO planilla.jpg`: 48 cuadros con su minuto, para elegir los momentos.
2. Copiar `plan-ejemplo.json` y poner los tramos. `dura` son los segundos que ocupa cada uno en el reel; la velocidad sale sola.
3. `python reel_preparacion.py prueba VIDEO plan.json prueba.jpg`: un cuadro de cada tramo ya recortado, para revisar que no se vea el grifo.
4. `python reel_preparacion.py reel VIDEO plan.json reel.mp4`: el reel.

En `recorte`, `arriba`, `abajo`, `izq` y `der` son la fracción del cuadro que se saca de cada lado (0.15 es 15 %). `centro_x` y `centro_y` mueven el encuadre dentro de lo que queda. Un tramo puede tener su propio recorte.

Los tiempos y recortes de `plan-ejemplo.json` son inventados: hay que cambiarlos mirando el video.
