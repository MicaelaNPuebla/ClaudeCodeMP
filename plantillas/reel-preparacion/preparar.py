"""Arma la carpeta public/ del reel con lo que ya está en este repo.

    python preparar.py

Copia logo, banderas, avión y tipografías, y pasa los clips del personaje y del avión 3D a imágenes
sueltas con transparencia. Si las tomas de cocina ya están en public/tramos/, también saca de ahí las
fotos fijas del remolino. Al final avisa qué falta poner a mano. Necesita ffmpeg en el PATH.
"""
import shutil
import subprocess
from pathlib import Path

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent.parent
PROD = REPO / "produccion"
PUB = AQUI / "public"
PLACA = AQUI / "placa-5-minutos" / "assets"

FUENTES = ["titan-one-latin-400-normal", "shrikhand-latin-400-normal", "dm-sans-latin-500-normal", "bebas-neue-latin-400-normal"]
CLIPS = ["viajero", "bandera-ar", "bandera-ve", "bandera-us", "tres", "mira", "aprueba", "sorpresa", "saluda"]
FICHAS = ["p01_tomate", "p02_tomate_cortado", "p03_zanahoria", "p04_pollo_desmenuzado", "p05_palta_abrir",
          "p07_palta_con_pollo", "p08_pollo_barbacoa", "p10_panceta_picada"]
TOMAS = FICHAS + ["p06_palta_cubos", "p09_panceta_feteada", "p11_panceta_dorada", "a01_base", "a02_ar_jamon", "a03_ar_zanahoria",
                  "a04_ar_tomate", "a05_ar_lechuga", "a06_ve_relleno", "a07_ve_palta", "a08_us_cheddar", "a09_us_panceta",
                  "a10_us_pollo", "a11_deco_alisar", "a12_deco_panceta", "a13_deco_palta"]


def copiar(origen, destino):
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origen, destino)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, args)], check=True)


def clip(origen, nombre):
    destino = PUB / "personaje" / "clips" / nombre
    destino.mkdir(parents=True, exist_ok=True)
    ffmpeg("-c:v", "libvpx-vp9", "-i", origen, "-c:v", "libwebp", "-quality", 92, "-pix_fmt", "yuva420p", destino / "%04d.webp")


marca = PUB / "marca"
copiar(PROD / "logo-centrado.png", marca / "logo-centrado.png")
copiar(AQUI / "recursos" / "a-entera.png", marca / "a-entera.png")
copiar(PROD / "avion.svg", marca / "avion.svg")
for b in ("ar", "ve", "us"):
    copiar(PROD / "banderas" / f"{b}.svg", marca / f"{b}.svg")
for f in FUENTES:
    copiar(PROD / "fonts" / f"{f}.woff2", marca / f"{f}.woff2")
for f in FUENTES[:2]:
    copiar(PROD / "fonts" / f"{f}.woff2", PLACA / "fonts" / f"{f}.woff2")
copiar(PROD / "avion.svg", PLACA / "avion.svg")
copiar(REPO / "personaje" / "personaje-sorprendido.png", PLACA / "personaje-sorprendido.png")
for c in CLIPS:
    print("personaje:", c)
    clip(PROD / "personaje-animado" / f"{c}.webm", c)
clip(PROD / "avion-3d" / "avion.webm", "avion")

for carpeta in ("tramos", "quietos", "fotos"):
    (PUB / carpeta).mkdir(parents=True, exist_ok=True)
for n in FICHAS:
    toma = PUB / "tramos" / f"{n}.mp4"
    if toma.exists():
        ffmpeg("-i", toma, "-vf", r"select=eq(n\,36),crop=1080:1080,scale=640:640", "-frames:v", 1, "-q:v", 2, PUB / "quietos" / f"{n}.jpg")
ultima = PUB / "tramos" / "p11_panceta_dorada.mp4"
if ultima.exists():
    ffmpeg("-i", ultima, "-vf", r"select=eq(n\,53)", "-frames:v", 1, "-q:v", 2, PUB / "quietos" / "p11.jpg")

faltan = [f"tramos/{n}.mp4" for n in sorted(TOMAS)] + ["fotos/entera.jpg", "fotos/vacia.jpg", "placa.mp4"]
faltan = [f for f in faltan if not (PUB / f).exists()]
print("\nFalta poner en public/ (medidas en el README):" if faltan else "\nEstá todo. Ya se puede previsualizar.")
for f in faltan:
    print("  -", f)
