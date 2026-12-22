# Vuelta a la Miga

Tortas de miga con sabores del mundo, en Mendoza. Este repositorio guarda la identidad de marca y las piezas para redes.

El design system completo (paleta, tipografías, componentes e íconos) vive en el artifact de Claude: https://claude.ai/artifact/XQfXaCBUuhQ8EXkHoCWKoW

## Carpetas

- `logos/`: logo liso y poroso, en SVG y PNG. "vuelta a la" va chico y centrado arriba de "MIGA", siempre sobre bordó `#6B1424`.
  - `logo-poroso`: logo principal, con la textura de miga. El SVG usa un filtro de pantalla, así que para imprimir conviene el PNG.
  - `logo-liso`: versión plana, para imprenta, sellos de una tinta y tamaños chicos.
- `personaje/`: las 9 expresiones del personaje (rodaja cuadrada sin corteza), con fondo transparente:
  - saludando, alegre, guiño, pensando, sorprendido, enamorado, festivo, viajero y señalando.
- `piezas/`: lo terminado para publicar.
  - `menu.png`: menú de historia, 1080 × 1920.
  - `estado-menu.png`: el mismo menú, acomodado para que el texto del estado de WhatsApp no tape los precios.
  - `estado-cierre-nochebuena.png`: recordatorio del cierre de pedidos del 22/12, con 3 cupos. `-quedan-2` y `-queda-1` son para cuando se vayan ocupando.
  - `reel.mp4`: reel de 22 s, 1080 × 1920, sin música.
- `produccion/`: lo necesario para regenerar las piezas.

## Paleta

| Nombre | Hex |
| --- | --- |
| Bordó | `#6B1424` |
| Vino | `#3F0E14` |
| Crema | `#F4EADB` |
| Kraft | `#D4B896` |
| Canela | `#9A5A35` |
| Oliva | `#4E5A3C` |

## Tipografías

Están en `produccion/fonts/`.

- **Titan One** y **Shrikhand**: títulos.
- **DM Sans**: textos.
- **Bebas Neue** y **Courier Prime**: estilo boleto (etiquetas y precios).

## Regenerar las piezas

Requiere Node con Playwright, Python 3 con Pillow y NumPy, y ffmpeg. Los comandos van desde `produccion/`.

### Menú

```sh
node shotm.js
```

Genera `menu.png`. Los textos y precios se editan en `menu.html`.

### Estados de WhatsApp

```sh
node shot-estados.js
```

Genera los estados en `piezas/` a partir de `estado-menu.html` y `estado-cierre-nochebuena.html`. Si cambia un precio en `menu.html`, cambialo también en `estado-menu.html`.

### Reel

```sh
python3 gen_reel.py
node render.js 30
ffmpeg -framerate 30 -i frames/%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart reel.mp4
```

- `gen_reel.py` arma `reel.html`, con escenas, textos y tiempos.
- `render.js` saca un cuadro por fotograma en `frames/`.
- ffmpeg arma el video.

### Personaje nuevo

Generá la imagen sobre fondo magenta liso `#FF00FF`, partiendo de `personaje/personaje-saludando.png`. Después recortala:

```sh
python3 recortar-magenta.py entrada.jpg ../personaje/personaje-nuevo.png
```

Antes de recortarla, revisá que no tenga corteza dorada: el personaje siempre es una rodaja cuadrada sin corteza.
