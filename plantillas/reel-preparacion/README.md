# Plantilla del reel de preparación ("La vuelta al mundo")

Versión aprobada el 28/12/2026. Es el proyecto con el que se armó: 1080 × 1920, 30 cuadros por segundo, 58,6 s, sin sonido (la música se agrega al publicar).

Está hecho en [Remotion](https://remotion.dev). La placa "5 minutos después" es de Hyperframes y vive en `placa-5-minutos/`.

**Este repo es público.** Los videos de la cocina, las fotos de la clienta y el reel terminado no se suben: están en la computadora de la marca. El `.gitignore` los deja afuera.

## Escenas, en orden

| # | Escena | Empieza | Dura | Texto en pantalla | Efecto | Cómo pasa a la siguiente |
|---|---|---|---|---|---|---|
| 0 | Placa inicial (bordó) | 0:00,0 | 4,6 s | logo · "Un viaje de sabores en cada porción" · "TRES PAÍSES EN UNA SOLA TORTA" · botón "Comencemos esta vuelta al mundo" | El pancito entra caminando con valija y pasaporte, se para y la A de MIGA recibe 3 mordidas | La toma siguiente entra desde la derecha |
| 1 | Ingredientes de Argentina (bordó) | 0:04,3 | 4,5 s | "PUNTO DE PARTIDA" · "Argentina" · "Zanahoria, huevo, jamón y queso" | Pancito con la bandera flameando; sello "PUNTO DE PARTIDA Argentina LISTO" en el último segundo | Se va por la izquierda y entra la otra |
| 2 | Ingredientes de Venezuela (bordó) | 0:08,5 | 6,3 s | "ESCALA" · "Venezuela" · "Pollo y palta, estilo reina pepiada" | Igual, con sello "ESCALA Venezuela LISTA" | Igual |
| 3 | Ingredientes de Estados Unidos (bordó) | 0:14,5 | 6,1 s | "DESTINO" · "Estados Unidos" · "Pollo BBQ y mucho bacon" | Igual, con sello "DESTINO Estados Unidos LISTO" | El marco se vuelve círculo |
| 4 | Remolino y avión (bordó) | 0:20,6 | 3,0 s | "¡Abróchense" / "los cinturones!" | Los ingredientes giran y se cierran; del centro sale el avión 3D de frente | El avión tapa la pantalla y hay corte |
| 5 | Base de pan (crema) | 0:23,7 | 1,0 s | sin texto | La toma se achica hasta su marco | Corte |
| 6 | Armado de Argentina (crema) | 0:24,7 | 6,6 s | "ARGENTINA" entre dos banderas | El pancito llega caminando, guiña y hace el 3 con la mano; aparecen tres estrellas | Corte, y el cartel sale por la izquierda |
| 7 | Armado de Venezuela (crema) | 0:31,3 | 4,4 s | "VENEZUELA" entre dos banderas | El pancito asoma desde atrás del marco y aprueba | Igual |
| 8 | Armado de Estados Unidos (crema) | 0:35,7 | 4,9 s | "ESTADOS UNIDOS" en dos renglones, entre dos banderas | El pancito mira la toma | Igual |
| 9 | Decoración (crema) | 0:40,6 | 4,5 s | "Último toque" / "antes de aterrizar" | El pancito aprueba | Fundido |
| 10 | Foto de la torta (bordó) | 0:44,7 | 3,4 s | "Llegó a destino" / "Cliente feliz" · "ARGENTINA · VENEZUELA · ESTADOS UNIDOS" | Foto tipo polaroid; el avión recorre la ruta hasta el ícono de ubicación | Corte |
| 11 | Placa del tiempo (bordó) | 0:48,1 | 2,1 s | "5" / "minutos después" | El pancito sorprendido tiembla y saltan miguitas | Corte |
| 12 | Bandeja vacía | 0:50,2 | 3,0 s | "¡Volaron!" / "Casi no quedó ni la miga" | La foto se acerca y el pancito asoma sorprendido | Fundido |
| 13 | Placa final (bordó) | 0:52,9 | 5,7 s | logo · "Un viaje de sabores en cada porción" · "TORTAS DE MIGA POR ENCARGO EN MENDOZA" · botón "Pedí la tuya por el formulario" | El pancito camina, se para, la A recibe 3 mordidas y saluda | Fin |

Las escenas se pisan unas décimas en las transiciones. Los tiempos salen de `src/tiempos.ts`, en cuadros.

## Estilo

**Colores:** bordó `#6B1424`, vino `#3F0E14`, crema `#F4EADB`, kraft `#D4B896`. Ingredientes y placas, sobre bordó; armado, sobre crema. El marco de la toma va siempre en el color contrario al fondo.

**Tipografías** (todas en `produccion/fonts/`):

| Uso | Letra | Tamaño |
|---|---|---|
| País, en ingredientes | Titan One | 98 px (58 si el nombre es largo) |
| País, en armado | Titan One, mayúsculas | 50 px |
| Etiqueta del pasaporte | Bebas Neue, mayúsculas | 42 px |
| Rellenos | DM Sans | 38 px |
| Franjas con frases | Shrikhand | 118 a 48 px: la segunda, siempre más chica y en el color contrario |
| Pie de las placas | Bebas Neue, mayúsculas | 54 px |
| Botón | Titan One | 42 px al inicio, 41 px al final |

**Medidas** (lienzo de 1080 × 1920):

- **Marco de la toma:** x 48, y 560, 984 × 1200, esquinas de 44 px, borde de 10 px.
- **Textos de ingredientes:** desde x 60, y 256. **Cartel de país en el armado:** x 48, y 366, con las banderas a 60 px del nombre.
- **Personaje:** entra siempre por la derecha y se para sobre el borde de arriba del marco, a escala 0,72. En las placas se para sobre la línea de y 1282, a escala 1,18. Nunca se espeja.
- **Logo de las placas:** 740 px de ancho, desde x 170, y 410. La frase tiene el ancho de MIGA.
- **Botón de la placa final:** el tamaño es fijo. Si cambia la frase, se achica la letra, no el botón.
- **Entradas:** los textos llegan desde la izquierda con un rebote corto.

**Mordidas de la A**, siempre de arriba hacia abajo, con el pancito ya parado y miguitas que caen:

| Placa | Primera | Segunda | Tercera | Ritmo | Logo terminado y quieto |
|---|---|---|---|---|---|
| Inicial | 0:02,5 | 0:02,8 | 0:03,1 | una cada 10 cuadros | cerca de 0,8 s |
| Final | 0:55,4 | 0:55,8 | 0:56,2 | una cada 12 cuadros | 2 s |

Los tres círculos son los de la máscara de `logos/logo-poroso.svg`. `recursos/a-entera.png` es la A de ese mismo archivo sin la máscara. Al terminar queda `logo-centrado.png` tal cual: no redibujarlo.

## Qué se cambia para un reel nuevo

1. **Tomas:** los videos de `public/tramos/`. Si cambian los nombres o las duraciones, `PREP` y `ARMADO` en `src/tiempos.ts`. El resto de los tiempos se acomoda solo.
2. **Encuadre:** el tercer número de cada toma en `src/tiempos.ts` (0 muestra lo de arriba, 100 lo de abajo).
3. **Textos:** `src/textos.json`. Los rellenos tienen que coincidir con `piezas/menu.png`.
4. **Fotos:** la torta entera y la bandeja vacía, con permiso de la persona que las mandó.
5. **Países:** banderas del cartel y clips del personaje, en `src/Reel.tsx` (buscar `bandera-ar` y `['ar', 've', 'us']`).

## Qué queda fijo

- El orden de las escenas, los colores, las tipografías y las medidas de arriba.
- Las dos placas: mismo diseño al abrir y al cerrar.
- "Punto de partida", "Escala" y "Destino", como en los pasaportes.
- El personaje: siempre la misma rodaja, con sus clips. En la mano del 3, el pulgar nace del costado de la palma.
- El botón final lleva al formulario, no a mensajes privados. No dice "link en la biografía", porque el mismo video va a WhatsApp.
- En ningún cuadro se ven el grifo, marcas ajenas, caras ni fechas.
- Menos de 60 s, para que entre en un estado de WhatsApp.

## Archivos que faltan a propósito

Van en `public/`, que git ignora. Videos: 1080 × 1920, 30 cuadros por segundo, sin sonido.

| Archivo | Duración |
|---|---|
| `tramos/p01_tomate.mp4`, `p02_tomate_cortado.mp4`, `p09_panceta_feteada.mp4`, `p10_panceta_picada.mp4` | 1,7 s |
| `tramos/p03_zanahoria.mp4`, `p04_pollo_desmenuzado.mp4`, `p05_palta_abrir.mp4`, `p06_palta_cubos.mp4`, `p11_panceta_dorada.mp4` | 1,8 s |
| `tramos/p07_palta_con_pollo.mp4`, `p08_pollo_barbacoa.mp4` | 1,9 s |
| `tramos/a01_base.mp4` | 1,0 s |
| `tramos/a02_ar_jamon.mp4` | 1,8 s |
| `tramos/a03_ar_zanahoria.mp4` | 1,9 s |
| `tramos/a04_ar_tomate.mp4` | 1,5 s |
| `tramos/a05_ar_lechuga.mp4` | 1,4 s |
| `tramos/a06_ve_relleno.mp4`, `a07_ve_palta.mp4` | 2,2 s |
| `tramos/a08_us_cheddar.mp4`, `a09_us_panceta.mp4` | 1,6 s |
| `tramos/a10_us_pollo.mp4` | 1,7 s |
| `tramos/a11_deco_alisar.mp4` | 1,2 s |
| `tramos/a12_deco_panceta.mp4` | 1,3 s |
| `tramos/a13_deco_palta.mp4` | 2,0 s |
| `placa.mp4` (se exporta de `placa-5-minutos/`) | 2,1 s |

| Foto | Medidas |
|---|---|
| `fotos/entera.jpg`, la torta entera | 899 × 1599 |
| `fotos/vacia.jpg`, la bandeja vacía | 720 × 1280 |

Para sacar las tomas de un video largo sirve `produccion/reel-preparacion/`.

Lo que ya está en el repo no se duplica; `preparar.py` lo copia de su lugar:

| Recurso | De dónde sale |
|---|---|
| Logo y avión de la ruta | `produccion/logo-centrado.png`, `produccion/avion.svg` |
| Banderas y tipografías | `produccion/banderas/`, `produccion/fonts/` |
| Clips del personaje | `produccion/personaje-animado/*.webm` |
| Avión 3D | `produccion/avion-3d/avion.webm` |
| Pancito sorprendido de la placa | `personaje/personaje-sorprendido.png` |

## Cómo se arma

Hacen falta Node, Python 3 y ffmpeg. Conviene trabajar sobre una copia del repo, fuera de OneDrive.

1. Poner las tomas y las fotos en `public/tramos/` y `public/fotos/`.
2. Desde esta carpeta:

```sh
npm ci
python preparar.py
```

3. Exportar la placa del tiempo y volver:

```sh
cd placa-5-minutos
npm run render -- --output ../public/placa.mp4
cd ..
```

4. Previsualizar:

```sh
npx remotion studio src/index.ts
```

5. Exportar:

```sh
npx remotion render src/index.ts Reel salida/reel.mp4 --crf=17 --pixel-format=yuv420p --color-space=bt709 --jpeg-quality=96 --muted
```

Antes de publicar, mirar el video cuadro por cuadro en las transiciones y comprobar que no se vean el grifo, marcas, caras ni fechas.
