#!/usr/bin/env python3
"""Arma la plancha A3 de stickers: python3 plancha.py -> ../../piezas/plancha-stickers-a3.pdf y .png
Requiere numpy, opencv-python-headless y Node con Playwright. Todas las medidas van en milímetros."""
import base64, math, os, subprocess, tempfile
import cv2, numpy as np
from objetos import OBJETOS, avion, B, C, K
AQUI = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.join(AQUI, '..', '..')
A3 = (297, 420); MARGEN = 10
E = 10                      # px por mm para calcular contornos
HALO, BORDE, SANGRE = 2.6, 1.6, 1.4   # halo bordó, borde crema hasta el corte, crema de más por fuera del corte
CORTE = '#A98055'
tmp = tempfile.mkdtemp()

def uri(img):
    return 'data:image/png;base64,' + base64.b64encode(cv2.imencode('.png', img)[1]).decode()

def shot(html, salida, w, h, k=''):
    # la página se arma en produccion/ para que resuelva las tipografías
    f = os.path.join(AQUI, '..', '.plancha-tmp.html')
    open(f, 'w').write(f'<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="brand.css"><style>@page{{size:{w}mm {h}mm;margin:0}}html,body{{margin:0;padding:0;background:none;display:block}}svg{{display:block}}</style>{html}')
    subprocess.run(['node', os.path.join(AQUI, 'shot.js'), f, salida, str(w), str(h), str(k)], check=True)
    os.remove(f)

def disco(r):
    r = int(round(r)); return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))

def contornos(alfa, distancias, cierre, pad):
    """Contorno suave del dibujo a cada distancia (mm). 'cierre' rellena los huecos para que se corte fácil a mano."""
    m = cv2.copyMakeBorder((alfa > 60).astype(np.uint8), *[pad]*4, cv2.BORDER_CONSTANT)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, disco(cierre*E))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if len(cs) > 1:                      # partes sueltas (corazones, papelitos): unirlas al cuerpo
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, disco(cierre*1.8*E))
        cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    lleno = np.zeros_like(m); cv2.drawContours(lleno, [max(cs, key=cv2.contourArea)], -1, 1, -1)
    d = cv2.distanceTransform(1-lleno, cv2.DIST_L2, 5)
    out = []
    for mm in distancias:
        f = cv2.GaussianBlur((d <= mm*E).astype(np.float32), (0, 0), 1.1*E) > .5
        c, _ = cv2.findContours(f.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        p = max(c, key=cv2.contourArea)[:, 0].astype(float)
        n = np.arange(-12, 13); g = np.exp(-n**2/50); g /= g.sum()
        p = np.stack([np.convolve(np.r_[p[-12:, i], p[:, i], p[:12, i]], g, 'valid') for i in (0, 1)], 1)
        out.append((p[::5]-pad)/E)
    return out

def camino(p, dx=0, dy=0):
    return 'M' + 'L'.join(f'{x+dx:.2f} {y+dy:.2f}' for x, y in p) + 'Z'

class Sticker:
    def __init__(s, nombre, arte, w, h, alfa, cierre, halo):
        s.nombre, s.arte, s.halo = nombre, arte, halo
        ds = ([HALO] if halo else []) + [HALO+BORDE if halo else 2.4]
        ds.append(ds[-1]+SANGRE)
        cs = contornos(alfa, ds, cierre, int(20*E))
        s.h = cs[0] if halo else None; s.corte, s.sangre = cs[-2:]
        s.x0, s.y0 = s.sangre.min(0); s.w, s.alto = s.sangre.max(0)-s.sangre.min(0)
    def svg(s, x, y):                    # x, y: esquina superior izquierda, con la sangre incluida
        dx, dy = x-s.x0, y-s.y0; s.pos = (dx, dy)
        o = f'<path d="{camino(s.sangre,dx,dy)}" fill="{C}"/><path d="{camino(s.corte,dx,dy)}" fill="none" stroke="{CORTE}" stroke-width=".25"/>'
        if s.halo: o += f'<path d="{camino(s.h,dx,dy)}" fill="{B}"/>'
        return o + f'<g transform="translate({dx:.2f} {dy:.2f})">{s.arte}</g>'

def personaje(archivo, alto):
    i = cv2.imread(archivo, -1); a = i[..., 3] > 60; ys, xs = np.where(a)
    i = i[ys.min():ys.max()+1, xs.min():xs.max()+1]; h, w = i.shape[:2]; an = alto*w/h
    alfa = cv2.resize(i[..., 3], (round(an*E), round(alto*E)), interpolation=cv2.INTER_AREA)
    return Sticker(os.path.basename(archivo), f'<image href="{uri(i)}" width="{an:.2f}" height="{alto}"/>', an, alto, alfa, 14, True)

def vectorial(nombre, arte, w, h, cierre, halo):
    f = os.path.join(tmp, 'v.png')
    shot(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">{arte}</svg>', f, w, h, E)
    return Sticker(nombre, arte, w, h, cv2.imread(f, -1)[..., 3], cierre, halo)

# ---------- rutas: puntos + produccion/avion.svg, con la proporción de instagram/post-1-presentacion.png ----------
AV = 9.2; U = AV/46                      # avión de 46 px -> 9,2 mm; el resto sigue la misma escala
def ruta(nombre, f, w, h, forma=''):
    t = np.linspace(0, 1, 4000); p = np.array([f(x) for x in t], float)
    p -= p.min(0); p *= min((w-12)/np.ptp(p[:, 0]), (h-8)/np.ptp(p[:, 1])); p += 9
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    en = lambda s: np.array([np.interp(s, L, p[:, i]) for i in (0, 1)])
    paso = 15 if forma else 20   # puntos más juntos en las curvas cerradas
    fin = L[-1]; pts = []
    for s in np.arange(fin-50*U, 0, -paso*U):
        if all(np.hypot(*(en(s)-q)) > 11*U for q in pts): pts.append(en(s))   # sin puntos encimados en los cruces
    o = ''.join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{3*U:.2f}" fill="{K}"/>' for x, y in pts)
    d = en(fin)-en(fin-2.5); q = en(fin)
    base = ''                            # relleno de la silueta: el dibujo de la ruta o un círculo
    if forma == 'circulo':
        c, rad = cv2.minEnclosingCircle(np.float32(np.vstack([p, [q+np.array(n)*AV*.45 for n in ((1, 0), (-1, 0), (0, 1), (0, -1))]])))
        base = f'<circle cx="{c[0]:.2f}" cy="{c[1]:.2f}" r="{rad:.2f}" fill="{B}"/>'
    elif forma: base = f'<path d="{camino(p[::20])}" fill="{B}"/>'
    return vectorial(nombre, base+o+avion(q[0], q[1], AV, K, math.degrees(math.atan2(d[1], d[0]))), w+14, h+18, 7, True)
pi = math.pi
def rulo(t):
    a = -1.1+t*(2*pi+2.2); return (.3*a+math.sin(a), -(1-math.cos(a)))
def corazon(t):
    a = pi+.25+t*(2*pi-1.35); return (16*math.sin(a)**3, -(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a)))
def espiral(t):
    a = math.sqrt(t)*3.6*pi+.5; r = .12+.88*math.sqrt(t); return (r*math.cos(a), r*math.sin(a))
RUTAS = [('arco', lambda t: (t*2-1, .42*(t*2-1)**2-.12*t), 62, 23),
         ('rulo', rulo, 60, 31, 'ruta'),
         ('onda', lambda t: (t*2.5*pi, -1.15*math.sin(t*2.5*pi)), 62, 24),
         ('espiral', espiral, 44, 34, 'circulo'),
         ('corazon', corazon, 44, 34, 'ruta'),
         ('despegue', lambda t: (t*2.4, -1.0*t**2.6+.12*math.sin(t*2*pi)), 60, 26)]

# ---------- logo ----------
def logo_transparente():
    """logo-centrado.png sin el fondo bordó, para que no se note el rectángulo de la imagen al imprimir."""
    i = cv2.imread(os.path.join(REPO, 'produccion', 'logo-centrado.png'))[..., :3].astype(np.float32)
    bg = np.median(i[:20].reshape(-1, 3), 0); v = np.array([0xDB, 0xEA, 0xF4], np.float32)-bg
    a = np.clip(((i-bg)@v)/(v@v)*1.5, 0, 1)[..., None]; a[a < .04] = 0
    f = np.clip((i-(1-a)*bg)/np.maximum(a, 1e-3), 0, 255)
    o = np.dstack([f, a*255]).astype(np.uint8); ys, xs = np.where(a[..., 0] > .3)
    o = o[ys.min()-4:ys.max()+5, xs.min()-4:xs.max()+5]
    return cv2.resize(o, None, fx=.7, fy=.7, interpolation=cv2.INTER_AREA)

def main():
    X0, Y0, AN = MARGEN, MARGEN, A3[0]-2*MARGEN
    sv, puestos = [], []
    # logos: 12 rectángulos pegados, se separan con cortes rectos
    COL, FIL, CH = 4, 3, 35; CW = AN/COL
    lg = logo_transparente(); lw = 61; lh = lw*lg.shape[0]/lg.shape[1]
    sv.append(f'<rect x="{X0}" y="{Y0}" width="{AN}" height="{FIL*CH}" fill="{B}"/>')
    img = uri(lg)
    sv.append(f'<defs><image id="logo" href="{img}" width="{lw}" height="{lh:.2f}"/></defs>')
    for r in range(FIL):
        for c in range(COL):
            sv.append(f'<use href="#logo" x="{X0+c*CW+(CW-lw)/2:.2f}" y="{Y0+r*CH+(CH-lh)/2:.2f}"/>')
    g = ''
    for c in range(COL+1): g += f'M{X0+c*CW} {Y0-4}v3M{X0+c*CW} {Y0+FIL*CH+1}v3'
    for r in range(FIL+1): g += f'M{X0-4} {Y0+r*CH}h3M{X0+AN+1} {Y0+r*CH}h3'
    sv.append(f'<path d="{g}" stroke="#555" stroke-width=".2"/>')
    g = ''.join(f'M{X0+c*CW-1.5} {Y0+r*CH}h3M{X0+c*CW} {Y0+r*CH-1.5}v3' for c in range(1, COL) for r in range(1, FIL))
    sv.append(f'<path d="{g}" stroke="{K}" stroke-width=".2"/>')
    # personajes y rutas
    P = lambda n, h=52: personaje(os.path.join(REPO, 'personaje', f'personaje-{n}.png'), h)
    R = [ruta(*r) for r in RUTAS]
    enam = personaje(os.path.join(AQUI, 'personaje-enamorado-sticker.png'), 54)
    filas = [[P('saludando'), P('pensando', 54), P('guino', 53), (R[0], R[1])],
             [P('alegre'), (R[2], R[3]), P('sorprendido', 54), P('viajero')],
             [(R[4], R[5]), enam, P('senalando', 54), P('festivo', 54)]]
    y = Y0+FIL*CH+5.2
    for fila in filas:
        cel = [c if isinstance(c, tuple) else (c,) for c in fila]
        an = [max(s.w for s in c) for c in cel]; alto = max(sum(s.alto for s in c)+(1.2*(len(c)-1)) for c in cel)
        hueco = (AN-sum(an))/(len(cel)-1); print('fila', round(y, 1), 'alto', round(alto, 1), 'hueco', round(hueco, 2))
        x = X0
        for c, a in zip(cel, an):
            hv = (alto-sum(s.alto for s in c))/(len(c)-1 if len(c) > 1 else 2); yy = y if len(c) > 1 else y+hv
            for s in c: sv.append(s.svg(x+(a-s.w)/2, yy)); puestos.append(s); yy += s.alto+hv
            x += a+hueco
        y += alto+1
    # objetos
    ob = [vectorial(n, f'<g transform="scale(.32)">{d}</g>', 32, 32, 4, False) for n, d in OBJETOS.items()]
    y += .5
    for f in (ob[0:6], ob[6:12]):
        alto = max(s.alto for s in f); hueco = (AN-sum(s.w for s in f))/5; x = X0
        print('objetos', round(y, 1), 'alto', round(alto, 1), 'hueco', round(hueco, 2))
        for s in f: sv.append(s.svg(x, y+(alto-s.alto)/2)); puestos.append(s); x += s.w+hueco
        y += alto+1.2
    print('termina en', round(y, 1), 'de', A3[1]-MARGEN/2)
    # control: ningún sticker puede pisar a otro
    acc = np.zeros((A3[1]*E, A3[0]*E), np.uint8)
    for s in puestos:
        m = np.zeros_like(acc); cv2.fillPoly(m, [np.int32((s.sangre+s.pos)*E)], 1)
        if (acc & m).any(): print('CHOCA', s.nombre)
        acc |= m
    sv.append(f'<g transform="translate({X0} 414.5)"><path d="M0 -1.500V1.500M0 0H50M50 -1.500V1.500" stroke="#555" stroke-width=".25" fill="none"/>'
              f'<text x="53" y="1" font-family="DM Sans" font-size="2.9" fill="#555">Esta línea tiene que medir 5 cm. Si mide menos, imprimí de nuevo al 100 %, sin "ajustar a la página".</text></g>')
    html = f'<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="420mm" viewBox="0 0 297 420">{"".join(sv)}</svg>'
    base = os.path.join(REPO, 'piezas', 'plancha-stickers-a3')
    shot(html, base+'.pdf', *A3)
    shot('<style>body{background:#fff!important}</style>'+html, base+'.png', *A3, 8)

main()
