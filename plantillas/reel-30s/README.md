# Plantilla del reel de 30 segundos

Versión aprobada el 23/12/2026. `reel-plantilla.mp4` es la referencia: 1080 × 1920, 30 s, sin música.
La carpeta trae todo lo que usa el reel. Los cambios que se hagan en `produccion/` no la afectan.

## Qué se cambia para reutilizarlo

En `produccion/gen_reel.py`, arriba de todo:

- `ARRIBA`: ocasión, en la primera escena.
- `CIERRE`: fecha límite de pedidos.
- `ENTREGA`: ocasión y fecha de entrega.

Antes de armarlo, comparar rellenos y precios con `piezas/menu.png`. Los de esta carpeta son los del 23/12/2026 y no se actualizan solos.
Las escenas, el orden, las medidas y los tiempos quedan como están.

## Escenas y orden de los componentes, de arriba hacia abajo

| Escena | Segundos | Fondo | Componentes |
|---|---|---|---|
| 1. Logo | 0 a 3,4 | bordó | ruta con avión, logo, "Un viaje de sabores en cada porción", personaje saludando, ocasión |
| 2. Destinos | 3,4 a 5,6 | crema | "Pasaporte de sabores", "4 destinos", "¿A dónde viajamos?", personaje con valija |
| 3. Argentina | 5,6 a 9,2 | bordó | ruta y sello "Próximo destino", bandera + nombre + bandera, torta, ingredientes, tres precios |
| 4. Venezuela | 9,2 a 12,8 | crema | igual que Argentina |
| 5. Estados Unidos | 12,8 a 16,4 | bordó | igual que Argentina, con el nombre en dos renglones |
| 6. Brasil | 16,4 a 20 | crema | igual que Argentina |
| 7. Vuelta al mundo | 20 a 24,6 | crema | "¿No te decidís? Elegí", título, "Combiná países en una misma torta", cuatro tortas, tres precios, personaje señalando, detalle de países por tamaño |
| 8. Cierre | 24,6 a 30 | bordó | logo, "Pedidos hasta el…", ocasión y entrega, botón "Pedí la tuya por mensaje", personaje guiñando, "Cupos limitados" |

## Cómo se arma

Trabajar sobre una copia de la carpeta, para no pisar la plantilla. Desde `produccion/`:

```
python3 gen_reel.py
node render.js 30
ffmpeg -framerate 30 -i frames/%04d.jpg -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart reel.mp4
```
