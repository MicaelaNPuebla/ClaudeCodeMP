#!/usr/bin/env python3
"""Hace caminar al personaje de la marca usando las ilustraciones aprobadas de ../../personaje/.

  python3 animar.py CLIP salida.webm      clips: mira, aprueba, saluda, sorpresa, tres,
                                          viajero, bandera-ar, bandera-ve, bandera-us
  python3 animar.py hoja salida.png       cuadros de todos los clips, para revisar

Cuerpo, cara, mochila, guantes y zapatillas se recortan de los PNG originales; brazos y piernas
se dibujan en cada cuadro para poder doblarlos. Entra caminando por la derecha y se detiene.
Salida: 1080 x 560, 30 fps, fondo transparente (VP9 con canal alfa).
"""
import math
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

AQUI = Path(__file__).resolve().parent
PNG = AQUI.parent.parent / "personaje"
FPS, ANCHO, ALTO = 30, 1080, 560
LW, LH = 1520, 1240            # lienzo del muñeco, en píxeles de la ilustración
OX, OY = 390, 290              # lugar de personaje-saludando.png dentro del lienzo
PISO = 868                     # suela, en coordenadas de la ilustración
ESCALA = 0.47
CICLO, PASO, APOYO = 0.72, 72, 0.56
VEL = 2 * PASO / (APOYO * CICLO)   # el cuerpo avanza lo mismo que retrocede el pie apoyado
MANO = 1.3                     # tamaño de la mano que hace el 3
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


def mano_tres():
    """Guante con tres dedos arriba y el pulgar plegado sobre la palma, modelado en volumen.

    Cada parte es una cápsula y se funden entre sí. El pulgar nace del costado de la palma, asoma
    apenas el nudillo y se pliega hacia adentro: solo la punta queda separada. Medidas de personaje-saludando.png.
    """
    sub = 2.0 * MANO
    ancho, alto = 190, 196
    yy, xx = np.mgrid[0:round(alto * sub), 0:round(ancho * sub)].astype(np.float32) / sub

    def capsula(p, a, b, ra, rb):
        a, b = np.float32(a), np.float32(b)
        d = b - a
        t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
        return np.linalg.norm(p - a - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t), t

    def fundir(d1, d2, k):
        h = np.maximum(k - np.abs(d1 - d2), 0) / k
        return np.minimum(d1, d2) - h * h * k / 4

    eje = np.float32([0.46, -0.888, 0])

    def distancia(p):
        d = capsula(p, (80, 126, 0), (104, 118, 0), 29, 27)[0]
        d = fundir(d, capsula(p, (84, 134, 0), (64, 156, 0), 29, 22)[0], 14)
        dedos = capsula(p, (80, 100, 2), (95, 29, 4), 13.5, 16)[0]
        dedos = fundir(dedos, capsula(p, (103, 101, 2), (137, 42, 4), 13.5, 15.5)[0], 3)
        dedos = fundir(dedos, capsula(p, (118, 115, 0), (162, 80, 2), 13, 14.5)[0], 3)
        d = fundir(d, dedos, 12)
        base = capsula(p, (66, 146, 8), (59, 118, 16), 19, 15.5)[0]
        d = fundir(d, base, 24)
        punta, t = capsula(p, (59, 118, 16), (92, 112, 35), 15.5, 14)
        d = fundir(d, punta, 1.5 + 15 * (1 - np.clip(t * 2.2, 0, 1)))
        # Puño del guante: un disco redondeado alrededor de la muñeca.
        q = p - np.float32([55, 169, 0])
        h = q @ eje
        r = np.linalg.norm(q - h[..., None] * eje, axis=-1)
        w = np.stack([np.maximum(r - 25, 0), np.maximum(np.abs(h) - 2.5, 0)], -1)
        return np.minimum(d, np.linalg.norm(w, axis=-1) - 7.5)

    p = np.stack([xx, yy, np.full_like(xx, 75)], -1).reshape(-1, 3)
    vivos = np.arange(len(p))
    for _ in range(70):
        d = distancia(p[vivos])
        p[vivos, 2] -= d * 0.85
        vivos = vivos[(d > 0.03) & (p[vivos, 2] > -45)]
        if not len(vivos):
            break
    toca = p[:, 2] > -30
    q = p[toca]
    e = 0.6
    n = np.stack([distancia(q + v) - distancia(q - v) for v in np.eye(3, dtype=np.float32) * e], -1)
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-6)
    luz = np.float32([-0.25, -0.62, 0.74])
    luz /= np.linalg.norm(luz)
    # Sombra en los pliegues y donde el pulgar tapa la palma.
    hueco = sum(np.clip((c - distancia(q + n * c)) / c, 0, 1) * f for c, f in ((4, 0.40), (10, 0.35), (18, 0.25)))
    tapa = np.min([np.clip(distancia(q + luz * c + n) / (0.22 * c), 0, 1) for c in (4, 8, 13, 19)], axis=0)
    claro = np.clip(0.42 + 0.58 * (n @ luz), 0, 1) * (1 - 0.62 * hueco) * (0.80 + 0.20 * tapa)
    borde = np.clip(1 - n[:, 2], 0, 1) ** 3
    f = np.clip(claro * 1.06 - 0.12 * borde, 0, 1)[:, None]
    color = np.float32([104, 116, 134]) * (1 - f) + np.float32([247, 250, 253]) * f
    im = np.zeros((len(p), 4), np.float32)
    im[toca, :3], im[toca, 3] = np.clip(color / 255, 0, 1), 1
    return cv2.resize(im.reshape(xx.shape + (4,)), (round(ancho * MANO), round(alto * MANO)), interpolation=cv2.INTER_AREA)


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
    tres = mano_tres()
    # Puño para el mástil: el mismo guante, con el pulgar acostado sobre los dedos.
    dedo = pulgar * poligono(pulgar.shape[:2], [(52, 0), (106, 0), (106, 70), (112, 92), (72, 92), (62, 72)], 1.2)
    puno = np.pad(pulgar * (1 - poligono(pulgar.shape[:2], [(0, 0), (150, 0), (150, 84), (100, 80), (62, 74), (0, 60)], 1.6)),
                  ((0, 0), (30, 0), (0, 0)))
    dedo = np.pad(dedo, ((0, 0), (30, 0), (0, 0)))
    sobre(puno, mover(dedo, giro(120, 92, -80, -4, 6), (puno.shape[1], puno.shape[0])))
    # Valija y pasaporte de personaje-viajero.png, llevados al tamaño de esta ilustración.
    via, f = leer("viajero"), 1.073
    valija = via * poligono(via.shape[:2], [(151, 460), (160, 454), (196, 458), (211, 470), (212, 485), (217, 500), (219, 520),
                                            (215, 545), (213, 562), (226, 600), (222, 700), (200, 818), (0, 818), (0, 562),
                                            (124, 560), (127, 530), (127, 510), (139, 489), (150, 477)], 0.8)
    rosa = (valija[..., 2] > valija[..., 1] * 1.6) & (valija[..., 0] > valija[..., 1] * 1.3) & (valija[..., 3] > 0.5)
    valija[rosa, :3] = 0.22
    valija = cv2.resize(valija[440:820, 0:240], None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC).clip(0, 1)
    pasaporte = via * poligono(via.shape[:2], [(738, 296), (784, 138), (903, 138), (903, 372), (822, 370), (800, 364), (785, 347),
                                               (778, 326), (784, 309)], 0.8)
    pasaporte = cv2.resize(pasaporte[135:375, 735:904], None, fx=f, fy=f, interpolation=cv2.INTER_CUBIC).clip(0, 1)
    # La tapa se aclara un poco: sobre el fondo bordó de la marca casi no se veía.
    tapa = (pasaporte[..., 2] > pasaporte[..., 1] * 2) & (pasaporte[..., 3] > 0.5)
    pasaporte[tapa, :3] = np.minimum(pasaporte[tapa, :3] * 1.45, 1)
    sorpresa = leer("sorprendido")
    return dict(mochila=mochila, correa=correa, tira=tira, caras=caras, zapa=zapa, mano=mano,
                pulgar=pulgar, abierta=abierta, tres=tres, puno=puno, valija=valija, pasaporte=pasaporte, sorpresa=sorpresa)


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


def bandera(lienzo, tela, x, y, t, grados):
    """Mástil y tela flameando hacia atrás. (x, y): donde lo agarra la mano."""
    ancho, alto, arriba, abajo = 390, 260, 470, 150
    capa = np.zeros((LH, LW, 4), np.float32)
    # Coordenadas de cada píxel dentro de la tela, con la ola que avanza desde el mástil.
    yy, xx = np.mgrid[0:LH, 0:LW].astype(np.float32)
    px, py = x + OX, y + OY - arriba + 14
    u = (px - xx) / (ancho * 0.95)
    uu = np.clip(u, 0, 1)
    fase = 2 * math.pi * (1.25 * uu - 1.5 * t)
    onda = (26 * np.sin(fase) * uu ** 0.8 + 16 * uu ** 2).astype(np.float32)
    v = (yy - py - onda) / alto
    mx = (uu * (tela.shape[1] - 1)).astype(np.float32)
    im = cv2.remap(tela, mx, (v * (tela.shape[0] - 1)).astype(np.float32), cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    borde = np.clip(np.minimum.reduce([u * ancho, (1 - u) * ancho, v * alto, (1 - v) * alto]) + 0.5, 0, 1)
    luz = 0.93 + 0.15 * np.cos(fase + 0.5) * np.clip(uu * 3, 0, 1)
    capa[..., :3] = np.clip(im * luz[..., None], 0, 1) * borde[..., None]
    capa[..., 3] = borde
    # Mástil de madera con punta dorada.
    cx = x + OX
    for g, col in ((15, (28, 52, 84)), (11, (52, 92, 138)), (4, (96, 140, 184))):
        c = tuple(v / 255 for v in col) + (1.0,)
        cv2.line(capa, (round((cx - (15 - g) * 0.12) * 16), round((y + OY - arriba) * 16)),
                 (round((cx - (15 - g) * 0.12) * 16), round((y + OY + abajo) * 16)), c, g, cv2.LINE_AA, 4)
    for g, col in ((14, (30, 110, 170)), (10, (60, 170, 225)), (4, (150, 220, 250))):
        cv2.circle(capa, (round((cx - (14 - g) * 0.3) * 16), round((y + OY - arriba - 8 - (14 - g) * 0.3) * 16)), g * 16,
                   tuple(v / 255 for v in col) + (1.0,), -1, cv2.LINE_AA, 4)
    sobre(lienzo, mover(capa, giro(cx, y + OY, grados), (LW, LH)))


def estrella(lienzo, x, y, radio, grados):
    """Estrella dorada con volumen, en coordenadas de la ilustración."""
    if radio < 1:
        return
    capa = np.zeros((LH, LW, 4), np.float32)
    for f, dx, col in ((1.0, 0, (22, 96, 150)), (0.86, 0, (52, 178, 240)), (0.5, -0.06, (120, 214, 252))):
        a = np.radians(grados - 90 + 36 * np.arange(10))
        r = radio * f * np.where(np.arange(10) % 2, 0.5, 1.0)
        pts = np.stack([x + OX + dx * radio + r * np.cos(a), y + OY + dx * radio + r * np.sin(a)], 1)
        color = tuple(v / 255 for v in col) + (1.0,)
        cv2.fillPoly(capa, [np.int32(pts * 16)], color, cv2.LINE_AA, 4)
        cv2.polylines(capa, [np.int32(pts * 16)], True, color, max(1, round(radio * 0.16 * f)), cv2.LINE_AA, 4)
    capa[..., :3] = cv2.GaussianBlur(capa[..., :3], (0, 0), 1.0) * capa[..., 3:]
    sobre(lienzo, capa)


def cuadro(p, fase, k, t, cara="normal", gesto=None, g=0.0, lleva=None):
    """fase: ciclo de caminata; k: cuánto camina; gesto: pulgar, saludo o tres; g: avance del gesto.
    lleva: "viajero" (valija y pasaporte) o la tela de una bandera."""
    lienzo = np.zeros((LH, LW, 4), np.float32)
    baja = k * (9 * math.cos(4 * math.pi * (fase - 0.04)))
    respira = (1 - k) * math.sin(2 * math.pi * t / 2.2)
    dy = baja + 3 * respira
    incl = k * (3.0 + 2.2 * math.sin(2 * math.pi * fase)) + (1 - k) * 0.8 * math.sin(2 * math.pi * t / 2.9)
    con_bandera, viaja = isinstance(lleva, np.ndarray), isinstance(lleva, str)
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
    if viaja:
        va = 4 * osc + 3 * (1 - k) * math.sin(2 * math.pi * t / 1.7)
        man = enc(840, 377) + np.float32([0, 5 * osc])
        miembro(lienzo, hom, enc(786, 428), man + np.float32([6, -4]), 44)
        pieza(lienzo, p["pasaporte"], (64, 231), man, va)
    elif gesto in ("saludo", "tres"):
        e = suave(g * 2.2)
        va = (11 if gesto == "saludo" else 3) * math.sin(2 * math.pi * t * (2.1 if gesto == "saludo" else 0.9)) * e
        man = reposo_m * (1 - e) + enc(868 + va * 1.2, 246) * e
        cod = (hom + man) / 2 + np.float32([22, 34])
        miembro(lienzo, hom, cod, man, 44)
        if e > 0.45:
            if gesto == "saludo":
                pieza(lienzo, p["abierta"], (62, 178), man, va)
            else:
                pieza(lienzo, p["tres"], (62 * MANO, 178 * MANO), man, va)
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
    if viaja:
        # La valija rueda: las ruedas quedan siempre en el piso.
        man = np.float32([158 + 5 * osc, PISO - 378])
        miembro(lienzo, hom, (hom + man) / 2 + np.float32([-22, -4]), man + np.float32([4, 12]), 44)
        pieza(lienzo, p["valija"], (194, 22), man, 0.8 * osc)
    elif con_bandera:
        man = enc(150, 404) + np.float32([5 * osc, 0])
        inc = -5 + 2.5 * osc + 1.2 * (1 - k) * math.sin(2 * math.pi * t / 2.6)
        miembro(lienzo, hom, (hom + man) / 2 + np.float32([10, 44]), man, 46)
        bandera(lienzo, lleva, man[0] - 58, man[1] - 40, t, inc)
        pieza(lienzo, p["puno"], (166, 170), man, inc)
    elif gesto == "pulgar":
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
    if gesto == "tres":
        # Tres estrellas sobre la mano: aparecen de a una, con rebote.
        for i, (x, y) in enumerate(((806, -46), (899, -74), (992, -46))):
            u = g - 0.55 - 0.22 * i
            if u > 0:
                salto = 1 - math.exp(-9 * u) * math.cos(15 * u)
                estrella(lienzo, x, y + 4 * math.sin(2 * math.pi * (t / 1.8 + i / 3)), 40 * salto, (i - 1) * 8)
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


CLIPS = {"mira": 6.0, "aprueba": 6.0, "saluda": 6.0, "sorpresa": 5.0, "tres": 6.5, "viajero": 6.0,
         "bandera-ar": 6.5, "bandera-ve": 6.5, "bandera-us": 6.5}


def generar(p, clip, solo=None):
    """Camina 2,6 s, frena y actúa. solo: lista de cuadros a dibujar."""
    camina, freno = 2.6, 0.35
    llega = 640
    lleva = "viajero" if clip == "viajero" else None
    if clip.startswith("bandera"):
        lleva = cv2.imread(str(AQUI / f"{clip}.png")).astype(np.float32) / 255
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
            elif clip == "tres" and q > 0.4:
                gesto, g = "tres", q - 0.4
                cara = "normal" if q < 0.8 else "guino" if q < 2.3 else "risa"
            elif clip == "bandera-us" and q > 0.5:
                gesto, g = "saludo", q - 0.5
                cara = "risa" if q > 0.9 else "normal"
            elif clip == "viajero" and q > 0.2:
                cara = "risa" if q > 0.7 else "normal"
            elif clip in ("mira", "bandera-ar", "bandera-ve") and q > (1.2 if clip == "bandera-ve" else 2.1):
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
            lienzo = cuadro(p, fase, k, t, cara, gesto, g, lleva)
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
