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
  - `estado-menu.png`: menú acomodado para que el texto del estado de WhatsApp no tape los precios.
  - `estado-cierre-nochebuena.png`: recordatorio del cierre de pedidos del 22/12, con 3 cupos. `-quedan-2` y `-queda-1` son para cuando se vayan ocupando.
  - `pasaportes-a3.pdf`: hoja A3 apaisada con 20 pasaportes de 10 × 5,5 cm para completar a mano. Se separan con cortes rectos.
  - `plancha-stickers-a3.pdf`: plancha A3 para imprimir y cortar a mano, con 12 logos, 8 personajes, 6 rutas en corazones y círculos, 7 objetos de viaje y 6 frases. El PNG es solo la vista previa.
  - `reel.mp4`: reel de 22 s, 1080 × 1920, sin música. Cierra con pedidos hasta el 22/12.
  - `reel-anio-nuevo.mp4`: reel de 30 s para la tanda del 31/12, con cierre el 29/12. Los nombres de los países van en un color liso que contraste con el fondo, con la bandera flameando a cada lado, sin mástil y a 60 px del nombre (`produccion/banderas/`).
- `piezas/cupos-completos-historia.png` y `piezas/cupos-completos-post.png`: aviso de pedidos cerrados. Se arman con `node produccion/shot-cupos.js`.
- `instagram/`: foto de perfil, tapas de historias destacadas y las 3 publicaciones fijas.
  - `instagram/rellenos/`: tres carruseles de 4 placas sobre el porqué de los rellenos de Venezuela, Estados Unidos y Brasil. Se arman con `python3 carruseles.py && node carruseles.js`, desde `produccion/`.
- `plantillas/reel-preparacion/`: proyecto del reel "La vuelta al mundo", aprobado el 28/12, con la guía de escenas y estilo. No incluye videos ni fotos.
- `produccion/`: lo necesario para regenerar las piezas.

## Orden de los componentes (piezas verticales)

Aprobado el 22/12 sobre `piezas/menu.png`. Las piezas nuevas siguen este orden, de arriba abajo:

1. Línea de puntos con el avión, separada de los bordes.
2. Logo "vuelta a la MIGA" grande, antes que cualquier texto.
3. Subtítulo "Un viaje de sabores en cada porción".
4. Bajada de ocasión (por ejemplo, "Tortas de miga para Navidad y Año Nuevo"), un poco separada del subtítulo.
5. Tarjetas de sabor con los tres tamaños: Pequeña, Mediana y Grande.
6. Monumentos y personaje viajero apoyados sobre la línea lisa del pie, sin línea de puntos abajo. Los monumentos van juntos al obelisco, con la misma separación entre ellos.
7. Pie con las medidas y la Vuelta al mundo.

## Medidas fijas (logo, frase y avión)

Aprobadas el 23/12 sobre `instagram/post-1-presentacion.png`. Valen para toda pieza nueva o editada:

- **Orden:** ruta de puntos con el avión, logo, frase, personaje o contenido, y texto del pie.
- **Logo:** el espacio entre "vuelta a la" y "MIGA" ya viene en `produccion/logo-centrado.png` y en `logos/`. No recortar ni separar las partes a mano.
- **Frase "Un viaje de sabores en cada porción":** siempre en una línea, del ancho de MIGA y a la misma distancia. Usar la clase `.marca` de `brand.css` y cambiar solo `--marca` (el ancho del logo): la frase y los espacios se ajustan en proporción.
- **Ícono de la ruta:** siempre `produccion/avion.svg`, de unos 46 px de largo en piezas de 1080 px de ancho, al final de la ruta y orientado con la línea. Ningún otro ícono.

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

- **Para un reel nuevo, partir de una copia de `plantillas/reel-30s/`**, la versión aprobada el 23/12/2026. Su README dice qué textos se cambian y qué queda fijo.
- Para la versión de Año Nuevo: `python3 gen_reel.py anio-nuevo`.
- `gen_reel.py` arma `reel.html`, con escenas, textos y tiempos. La duración de cada escena se cambia al principio (`T1`, `D`, `DB`, `DF`).
- `render.js` saca un cuadro por fotograma en `frames/`.
- ffmpeg arma el video.

### Piezas de Instagram

```sh
node instagram.js
```

Genera los PNG de `instagram/`. Los textos y precios se editan en `instagram.html` y tienen que coincidir con `menu.html`.

### Plancha de stickers

```sh
cd stickers && python3 plancha.py
```

Requiere `opencv-python-headless`. Genera `piezas/plancha-stickers-a3.pdf` y `.png`. Los objetos se dibujan en `objetos.py`; los tamaños, las rutas, las frases y el orden están en `plancha.py`. Si dos stickers se pisan, el script avisa con "CHOCA".

### Hoja de pasaportes

```sh
cd stickers && python3 pasaportes.py
```

Genera `piezas/pasaportes-a3.pdf` y `.png`. Las filas pares van cabeza abajo a propósito, para que un corte desviado no deje un filo de otro color.

### Personaje nuevo

Generá la imagen sobre fondo magenta liso `#FF00FF`, partiendo de `personaje/personaje-saludando.png`. Después recortala:

```sh
python3 recortar-magenta.py entrada.jpg ../personaje/personaje-nuevo.png
```

Antes de recortarla, revisá que no tenga corteza dorada: el personaje siempre es una rodaja cuadrada sin corteza.
