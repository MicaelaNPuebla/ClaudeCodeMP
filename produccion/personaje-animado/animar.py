#!/usr/bin/env python3
"""Hace caminar al personaje de la marca usando las ilustraciones aprobadas de ../../personaje/.

  python3 animar.py CLIP salida.webm      clips: mira, aprueba, saluda, sorpresa
  python3 animar.py hoja salida.png       cuadros de todos los clips, para revisar

Cuerpo, cara, mochila, guantes y zapatillas se recortan de los PNG originales; brazos y piernas
se dibujan en cada cuadro para poder doblarlos. Entra caminando por la derecha y se detiene.
Salida: 1080 x 460, 30 fps, fondo transparente (VP9 con canal alfa).
"""
import math
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

AQUI = Path(__file__).resolve().parent
PNG = AQUI.parent.parent / "personaje"
FPS, ANCHO, ALTO = 30, 1080, 460
LW, LH = 1240, 1060            # lienzo del muñeco, en píxeles de la ilustración
OX, OY = 110, 110              # lugar de personaje-saludando.png dentro del lienzo
PISO = 868                     # suela, en coordenadas de la ilustración
ESCALA = 0.47
CICLO, PASO, APOYO = 0.72, 72, 0.56
VEL = 2 * PASO / (APOYO * CICLO)   # el cuerpo avanza lo mismo que retrocede el pie apoyado
FRENA = 0.36
CUERPO = np.array([(243, 52), (290, 34), (738, 12), (746, 30), (780, 580), (770, 590), (330, 634), (281, 624)])


def leer(nombre):
    im = cv2.imread(str(PNG / f"personaje-{nombre}.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    im[..., :3] *= im[..., 3:]
    return im


def sobre(base, capa):
    base *= 1 - capa[..., 3:]
    base += capa


def mover(im, m, tam):
    return cv2.warpAffine(im, np.float32(m), tam, flags=cv2.INTER_LINEAR)


def giro(cx, cy, grados, dx=0, dy=0, sx=1.0, sy=1.0):
    """Escala y gira alrededor de (cx, cy) y después desplaza."""
    a = math.radians(grados)
    c, s = math.cos(a), math.sin(a)
    r = np.array([[c * sx, -s * sy], [s * sx, c * sy]])
    t = np.array([cx + dx, cy + dy]) - r @ np.array([cx, cy])
    return np.hstack([r, t[:, None]])


def poligono(forma, puntos, borde=1.2):
    m = np.zeros(forma, np.float32)
    cv2.fillPoly(m, [np.int32(puntos)], 1.0, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), borde)[..., None]


def recorte(im, x0, y0, x1, y1):
    return im[y0:y1, x0:x1].copy()


def preparar():
    sal, sen, ale, gui = (leer(n) for n in ("saludando", "senalando", "alegre", "guino"))
    h, w = sal.shape[:2]
    tam = (w, h)
    # Las otras ilustraciones se llevan al lugar de "saludando" con las esquinas del pan.
    ref = np.float32([(245, 52), (740, 20), (777, 582), (330, 632)])
    esq = {"sen": [(102, 54), (598, 20), (637, 583), (189, 632)],
           "ale": [(226, 52), (674, 20), (707, 522), (301, 567)],
           "gui": [(199, 50), (712, 20), (749, 600), (290, 651)]}
    alin = {}
    for k, im in (("sen", sen), ("ale", ale), ("gui", gui)):
        m, _ = cv2.estimateAffine2D(np.float32(esq[k]), ref)
        alin[k] = mover(im, m, tam)

    pan = poligono((h, w), CUERPO)
    cuerpo = sal * pan
    correa = sal.copy()
    correa[:, :745] = 0
    correa[:, 800:] = 0
    correa[:250] = 0
    correa[500:] = 0
    correa[:345, 789:] = 0
    mochila = np.zeros_like(sal)
    mochila[225:600, 150:236] = alin["sen"][225:600, 150:236]
    mochila[225:600, 236:330] = sal[225:600, 236:330]
    tira = sal * poligono((h, w), [(232, 284), (268, 282), (304, 308), (326, 372), (322, 452), (318, 486), (296, 544),
                                   (272, 540), (284, 440), (290, 390), (280, 334), (262, 306), (232, 304)], 0.8)

    def cara(parches):
        c = cuerpo.copy()
        for im, (x0, y0, x1, y1) in parches:
            m = np.zeros((h, w), np.float32)
            m[y0:y1, x0:x1] = 1
            m = cv2.GaussianBlur(m, (0, 0), 7)[..., None] * pan
            c = c * (1 - m) + im * m
        return c

    # Mirada hacia abajo y adelante: se corre cada iris dentro del blanco del ojo.
    abajo = cuerpo.copy()
    for (ix, iy, r), blanco in (((446, 251, 41), ((444, 245), (52, 51))), ((620, 240, 38), ((632, 231), (47, 51)))):
        ojo = np.zeros((h, w), np.float32)
        cv2.ellipse(ojo, blanco[0], blanco[1], 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        ojo = cv2.GaussianBlur(ojo, (0, 0), 1.2)[..., None]
        disco = np.zeros((h, w), np.float32)
        cv2.circle(disco, (ix, iy), r, 1.0, -1, cv2.LINE_AA)
        disco = cv2.GaussianBlur(disco, (0, 0), 1.2)[..., None]
        corr = np.float32([[1, 0, 10], [0, 1, 15]])
        iris, disco2 = mover(cuerpo, corr, tam), cv2.warpAffine(disco, corr, tam)[..., None]
        sombra = np.clip(0.90 + (np.arange(h) - iy + 40)[:, None, None] / 800, 0.8, 0.97)
        limpio = np.ones((h, w, 4), np.float32)
        limpio[..., :3] = sombra
        d = disco * ojo
        abajo = abajo * (1 - d) + limpio * d
        d = disco2 * ojo
        abajo = abajo * (1 - d) + iris * d
    caras = {"normal": cuerpo, "mira": abajo,
             "risa": cara([(alin["ale"], (345, 80, 740, 470))]), "guino": cara([(alin["gui"], (345, 80, 740, 470))])}

    zapa = recorte(gui, 505, 715, 725, 875)
    # Se borra la pierna dibujada que asoma por la caña.
    zapa *= 1 - poligono(zapa.shape[:2], [(25, 0), (105, 0), (100, 9), (66, 13), (34, 20)], 1.0)
    mano = recorte(gui, 775, 462, 895, 642)
    pulgar = recorte(gui, 10, 225, 160, 440)
    pulgar *= 1 - poligono(pulgar.shape[:2], [(139, 150), (160, 140), (160, 215), (120, 215)], 1.0)
    # Se quita la mochila que se ve detrás del guante.
    pulgar *= 1 - poligono(pulgar.shape[:2], [(106, 0), (150, 0), (150, 168), (136, 156), (129, 128), (119, 112), (114, 84), (104, 74)], 0.8)
    pulgar *= 1 - poligono(pulgar.shape[:2], [(98, 207), (150, 195), (150, 215), (98, 215)], 0.8)
    abierta = recorte(sal, 815, 60, 1005, 256)
    abierta *= 1 - poligono(abierta.shape[:2], [(28, 178), (60, 186), (92, 194), (92, 196), (0, 196), (0, 170)], 1.0)
    sorpresa = leer("sorprendido")
    return dict(mochila=mochila, correa=correa, tira=tira, caras=caras, zapa=zapa, mano=mano,
                pulgar=pulgar, abierta=abierta, sorpresa=sorpresa)


def curva(a, b, c, n=26):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t ** 2 * c


def miembro(lienzo, a, codo, b, grosor, tono=1.0):
    """Brazo o pierna: un tubo con el mismo marrón y la misma luz que la ilustración."""
    p = curva(*(np.float32(v) + (OX, OY) for v in (a, codo, b)))
    x0, y0 = np.maximum(np.floor(p.min(0) - grosor).astype(int), 0)
    x1, y1 = np.ceil(p.max(0) + grosor).astype(int)
    capa = np.zeros((y1 - y0, x1 - x0, 4), np.float32)
    n = 9
    for i in range(n):
        f = i / (n - 1)
        col = (np.float32([22, 30, 52]) * (1 - f) + np.float32([52, 76, 122]) * f) / 255 * tono
        d = np.float32([-0.16, -0.10]) * grosor * f
        pts = np.int32(np.round((p + d - (x0, y0)) * 16))
        cv2.polylines(capa, [pts], False, (*map(float, col), 1.0), max(1, round(grosor * (1 - 0.86 * f))), cv2.LINE_AA, 4)
    capa[..., :3] = cv2.GaussianBlur(capa[..., :3], (0, 0), 1.6) * capa[..., 3:]
    sobre(lienzo[y0:y1, x0:x1], capa)


def pieza(lienzo, im, ancla, destino, grados, espejo=False, tono=1.0):
    ax, ay = ancla
    if espejo:
        im, ax = im[:, ::-1], im.shape[1] - ax
    m = giro(ax, ay, grados, destino[0] + OX - ax, destino[1] + OY - ay)
    capa = mover(im, m, (LW, LH))
    if tono != 1:
        capa[..., :3] *= tono
    sobre(lienzo, capa)


def suave(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def pie(fase, k):
    """Posición del tobillo respecto de la cadera, altura y giro de la zapatilla. k: 1 camina, 0 quieto."""
    fase %= 1
    if fase < APOYO:
        u = fase / APOYO
        x, y = PASO * (1 - 2 * u), 0.0
        ang = -20 * (1 - suave(u / 0.22)) + 24 * suave((u - 0.72) / 0.28)
    else:
        u = (fase - APOYO) / (1 - APOYO)
        x = -PASO + 2 * PASO * suave(u)
        y = -46 * math.sin(math.pi * u) ** 0.9
        ang = 24 * (1 - suave(u / 0.55)) - 20 * suave((u - 0.5) / 0.5)
    # Al girar la zapatilla apoyada, el tobillo sube para que no se hunda en el piso.
    y -= abs(math.sin(math.radians(ang))) * (62 if ang > 0 else 22)
    return x * k, y * k, ang * k


def cuadro(p, fase, k, t, cara="normal", gesto=None, g=0.0):
    """fase: ciclo de caminata; k: cuánto camina; gesto: pulgar o saludo; g: avance del gesto."""
    lienzo = np.zeros((LH, LW, 4), np.float32)
    baja = k * (9 * math.cos(4 * math.pi * (fase - 0.04)))
    respira = (1 - k) * math.sin(2 * math.pi * t / 2.2)
    dy = baja + 3 * respira
    incl = k * (3.0 + 2.2 * math.sin(2 * math.pi * fase)) + (1 - k) * 0.8 * math.sin(2 * math.pi * t / 2.9)
    if gesto:
        dy -= 16 * math.sin(math.pi * min(g * 1.3, 1))
    sy = 1 - 0.010 * k * math.cos(4 * math.pi * (fase - 0.04)) + 0.006 * respira
    m = giro(530, 625, incl, 0, dy, 2 - sy, sy)
    enc = lambda x, y: m @ np.float32([x, y, 1])

    piernas = []
    for cadx, cady, reposo, f, tono in ((590, 588, 588, fase + 0.5, 0.86), (440, 600, 436, fase, 1.0)):
        x, y, ang = pie(f, k)
        cad = enc(cadx, cady)
        centro = reposo + k * (516 - reposo) * 0.55
        tob = np.float32([centro + x, 738 + y])
        rod = (cad + tob) / 2 + np.float32([k * (16 + max(0, -y) * 0.75) + 2, 0])
        piernas.append((cad, rod, tob, ang, tono))
    for cad, rod, tob, ang, tono in piernas:
        fin = tob + np.float32([4 * math.sin(math.radians(ang)), 14])
        miembro(lienzo, cad, rod, fin, 46, tono)
        pieza(lienzo, p["zapa"], (62, 20), tob, ang, tono=tono)

    osc = math.sin(2 * math.pi * (fase + 0.22)) * k
    # Brazo de adelante: queda detrás del pan.
    hom, reposo_m = enc(762, 318), enc(842 - 30 * k, 470)
    if gesto == "saludo":
        e = suave(g * 2.2)
        va = 11 * math.sin(2 * math.pi * t * 2.1) * e
        man = reposo_m * (1 - e) + enc(868 + va * 1.2, 246) * e
        cod = (hom + man) / 2 + np.float32([22, 34])
        miembro(lienzo, hom, cod, man, 44)
        if e > 0.45:
            pieza(lienzo, p["abierta"], (62, 178), man, va)
        else:
            pieza(lienzo, p["mano"], (62, 20), man, -60 * e)
    else:
        man = reposo_m + np.float32([-osc * 58, -abs(osc) * 26])
        cod = (hom + man) / 2 + np.float32([24, -8])
        miembro(lienzo, hom, cod, man, 44)
        pieza(lienzo, p["mano"], (62, 20), man, osc * 26)

    todo = np.zeros((LH, LW, 4), np.float32)
    m_l = np.array(m)
    m_l[:, 2] += (OX, OY)
    sobre(todo, mover(p["mochila"], m_l, (LW, LH)))
    sobre(todo, mover(p["correa"], m_l, (LW, LH)))
    sobre(todo, mover(p["caras"][cara], m_l, (LW, LH)))
    sobre(lienzo, todo)

    # Brazo de atrás: pasa por delante de la mochila y por debajo de la tira.
    hom = enc(276, 352)
    if gesto == "pulgar":
        e = suave(g * 2.2)
        man = enc(186, 500) * (1 - e) + enc(148, 398) * e
        cod = (hom + man) / 2 + np.float32([10, 44])
        miembro(lienzo, hom, cod, man, 46)
        if e > 0.4:
            pieza(lienzo, p["pulgar"], (136, 170), man, -6 + 12 * (1 - e))
        else:
            pieza(lienzo, p["mano"], (62, 20), man, 20, espejo=True)
    else:
        man = enc(196, 500) + np.float32([osc * 66 + 6 * k, -abs(osc) * 24])
        cod = (hom + man) / 2 + np.float32([-30, 10])
        miembro(lienzo, hom, cod, man, 46)
        pieza(lienzo, p["mano"], (62, 20), man, -osc * 26 + 8, espejo=True)
    sobre(lienzo, mover(p["tira"], m_l, (LW, LH)))
    return lienzo


def salida(lienzo, x, estira=1.0):
    """Pasa el muñeco al cuadro final, espejado: camina hacia la izquierda. x: centro del cuerpo."""
    sx, sy = ESCALA * (2 - estira), ESCALA * estira
    # Se achica a la mitad con promedio y después se ajusta, para que no aparezca dentado.
    chico = cv2.resize(lienzo, None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA)
    m = [[-sx * 2, 0, x + sx * (512 + OX)], [0, sy * 2, ALTO - 10 - sy * (PISO + OY)]]
    im = mover(chico, m, (ANCHO, ALTO))
    a = im[..., 3:]
    rgb = np.where(a > 1e-3, im[..., :3] / np.maximum(a, 1e-3), 0)
    return (np.clip(np.dstack([rgb, a]), 0, 1) * 255 + 0.5).astype(np.uint8)


CLIPS = {"mira": 6.0, "aprueba": 6.0, "saluda": 6.0, "sorpresa": 5.0}


def generar(p, clip, solo=None):
    """Camina 2,6 s, frena y actúa. solo: lista de cuadros a dibujar."""
    camina, freno = 2.6, 0.35
    llega = 640
    rec = VEL * ESCALA * (camina + freno / 2)
    for n in range(round(CLIPS[clip] * FPS)):
        if solo is not None and n not in solo:
            continue
        t = n / FPS
        s = min(max((t - camina) / freno, 0), 1)
        k = 1 - suave(s)
        # Distancia recorrida: velocidad constante y frenado parejo.
        av = min(t, camina) + (freno * (s - s ** 2 / 2))
        fase = (av - camina - freno / 2) / CICLO + 0.28
        x = llega + rec - VEL * ESCALA * av
        q = t - camina - freno
        cara, gesto, g, est = "normal", None, 0.0, 1.0
        if q >= 0:
            cara = "mira"
            if clip == "aprueba" and q > 0.9:
                gesto, g = "pulgar", q - 0.9
                cara = "guino" if 1.25 < q < 2.0 else "risa" if q >= 2.0 else "normal"
            elif clip == "saluda" and q > 0.3:
                gesto, g = "saludo", q - 0.3
                cara = "risa" if q > 0.7 else "normal"
            elif clip == "mira" and q > 2.1:
                cara = "risa"
        if cara in ("normal", "mira") and any(abs(t - b) < 0.05 for b in (0.9, 2.2, 3.7, 4.6)):
            cara = "risa"
        if clip == "sorpresa" and q > 0.45:
            u = q - 0.45
            est = 1 + 0.16 * math.exp(-5 * u) * math.cos(17 * u + 0.6)
            lienzo = np.zeros((LH, LW, 4), np.float32)
            im = p["sorpresa"]
            tx = 243 - 102 + OX + 1.5 * math.sin(34 * u) * math.exp(-u)
            sobre(lienzo, mover(im, [[1, 0, tx - 1], [0, 1, PISO + OY - 910]], (LW, LH)))
        else:
            lienzo = cuadro(p, fase, k, t, cara, gesto, g)
        yield n, salida(lienzo, x, est)


def video(p, clip, destino):
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{ANCHO}x{ALTO}",
                           "-r", str(FPS), "-i", "-", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-crf", "18",
                           "-b:v", "0", "-row-mt", "1", "-auto-alt-ref", "0", str(destino)], stdin=subprocess.PIPE)
    for _, im in generar(p, clip):
        ff.stdin.write(cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA).tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg falló")


def hoja(p, destino):
    filas = []
    for clip, dur in CLIPS.items():
        ns = [10, 24, 30, 36, 42, 48, 54, 62] + [round(v) for v in np.linspace(92, dur * FPS - 1, 4)]
        ims = []
        for _, im in generar(p, clip, set(ns)):
            a = im[..., 3:] / 255.0
            fondo = np.full(im.shape[:2] + (3,), (90, 130, 120), np.uint8)
            ims.append((im[..., :3] * a + fondo * (1 - a)).astype(np.uint8)[:, 380:])
        filas.append(np.vstack([np.hstack(ims[:6]), np.hstack(ims[6:])]))
    cv2.imwrite(str(destino), cv2.resize(np.vstack(filas), None, fx=0.48, fy=0.48, interpolation=cv2.INTER_AREA))


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in (*CLIPS, "hoja"):
        sys.exit(__doc__)
    piezas = preparar()
    if sys.argv[1] == "hoja":
        hoja(piezas, sys.argv[2])
    else:
        video(piezas, sys.argv[1], sys.argv[2])
