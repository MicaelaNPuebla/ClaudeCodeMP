#!/usr/bin/env python3
"""Arma un reel vertical acelerado (1080 x 1920, 30 fps, sin audio) a partir de un video largo.

  python reel_preparacion.py cuadros VIDEO salida.jpg            planilla con 48 cuadros y su minuto
  python reel_preparacion.py prueba  VIDEO plan.json salida.jpg  un cuadro de cada tramo, ya recortado
  python reel_preparacion.py reel    VIDEO plan.json salida.mp4  el reel terminado

Necesita ffmpeg y ffprobe instalados. El video original no se modifica.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ANCHO, ALTO, FPS = 1080, 1920, 30


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def duracion(video):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
        check=True, capture_output=True, text=True)
    return float(r.stdout)


def segundos(t):
    """Acepta segundos (90), "mm:ss" o "h:mm:ss"."""
    total = 0.0
    for parte in str(t).split(":"):
        total = total * 60 + float(parte)
    return total


def reloj(t):
    t = int(t)
    return f"{t // 3600}:{t // 60 % 60:02}:{t % 60:02}"


def encuadre(rec):
    """Recorte 9:16 más grande que entra en la zona que queda al sacar los bordes.

    izq, der, arriba y abajo son la fracción del cuadro que se saca de cada lado.
    centro_x y centro_y (0 a 1) ubican el recorte dentro de esa zona.
    """
    izq, der = rec.get("izq", 0), rec.get("der", 0)
    arr, aba = rec.get("arriba", 0), rec.get("abajo", 0)
    cx, cy = rec.get("centro_x", 0.5), rec.get("centro_y", 0.5)
    w, h = f"(iw*{1 - izq - der:.4f})", f"(ih*{1 - arr - aba:.4f})"
    cw, ch = f"min({w},{h}*9/16)", f"min({h},{w}*16/9)"
    return (f"crop=w='{cw}':h='{ch}'"
            f":x='iw*{izq:.4f}+({w}-ow)*{cx}':y='ih*{arr:.4f}+({h}-oh)*{cy}',"
            f"scale={ANCHO}:{ALTO}:flags=lanczos,setsar=1")


def leer_plan(ruta, total):
    plan = json.loads(Path(ruta).read_text(encoding="utf-8"))
    tramos = []
    for n, t in enumerate(plan["tramos"], 1):
        desde, hasta, dura = segundos(t["desde"]), segundos(t["hasta"]), float(t["dura"])
        if not 0 <= desde < hasta <= total + 1 or dura <= 0:
            sys.exit(f"Tramo {n}: revisar desde, hasta y dura (el video dura {reloj(total)}).")
        tramos.append((desde, hasta, dura, {**plan.get("recorte", {}), **t.get("recorte", {})}))
    return tramos


def planilla(imagenes, salida, columnas):
    filas = -(-len(imagenes) // columnas)
    ffmpeg("-i", imagenes[0].parent / "%03d.jpg", "-vf",
           f"tile={columnas}x{filas}:padding=6:color=white", "-frames:v", 1, "-q:v", 3, salida)


def cuadros(video, salida, cantidad=48):
    total = duracion(video)
    with tempfile.TemporaryDirectory() as tmp:
        hechas = []
        for i in range(cantidad):
            t = total * (i + 0.5) / cantidad
            img = Path(tmp) / f"{i + 1:03}.jpg"
            texto = reloj(t).replace(":", r"\:")
            ffmpeg("-ss", t, "-i", video, "-frames:v", 1, "-vf",
                   "scale=320:320:force_original_aspect_ratio=decrease,"
                   f"drawtext=text='{texto}':x=8:y=8:fontsize=26:fontcolor=white:box=1:boxcolor=black@0.7:boxborderw=5",
                   img)
            hechas.append(img)
        planilla(hechas, salida, 8)


def prueba(video, plan, salida):
    tramos = leer_plan(plan, duracion(video))
    with tempfile.TemporaryDirectory() as tmp:
        hechas = []
        for i, (desde, hasta, _, rec) in enumerate(tramos, 1):
            img = Path(tmp) / f"{i:03}.jpg"
            ffmpeg("-ss", (desde + hasta) / 2, "-i", video, "-frames:v", 1,
                   "-vf", encuadre(rec) + ",scale=360:-2", img)
            hechas.append(img)
        planilla(hechas, salida, min(4, len(hechas)))


def reel(video, plan, salida):
    tramos = leer_plan(plan, duracion(video))
    with tempfile.TemporaryDirectory() as tmp:
        partes = []
        for i, (desde, hasta, dura, rec) in enumerate(tramos, 1):
            vel = (hasta - desde) / dura
            print(f"Tramo {i}/{len(tramos)}: {reloj(desde)} a {reloj(hasta)}, {vel:.0f}x, {dura:g} s", flush=True)
            parte = Path(tmp) / f"{i:03}.mp4"
            # Primero se descartan los cuadros que sobran, para recortar y escalar solo los que se usan.
            ffmpeg("-ss", desde, "-t", hasta - desde, "-i", video, "-an", "-vf",
                   f"setpts=(PTS-STARTPTS)/{vel:.6f},fps={FPS},{encuadre(rec)},format=yuv420p",
                   "-frames:v", round(dura * FPS), "-c:v", "libx264", "-crf", 17, "-preset", "medium", parte)
            partes.append(parte)
        lista = Path(tmp) / "lista.txt"
        lista.write_text("".join(f"file '{p.name}'\n" for p in partes), encoding="utf-8")
        ffmpeg("-f", "concat", "-i", lista, "-c", "copy", "-movflags", "+faststart", salida)
    print(f"Listo: {salida}, {duracion(salida):.1f} s")


if __name__ == "__main__":
    modos = {"cuadros": (cuadros, 2), "prueba": (prueba, 3), "reel": (reel, 3)}
    if len(sys.argv) < 2 or sys.argv[1] not in modos or len(sys.argv) - 2 != modos[sys.argv[1]][1]:
        sys.exit(__doc__)
    modos[sys.argv[1]][0](*sys.argv[2:])
