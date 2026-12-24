#!/usr/bin/env python3
"""Arma la plancha A3 de stickers: python3 plancha.py -> ../../piezas/plancha-stickers-a3.pdf y .png
Requiere numpy, opencv-python-headless y Node con Playwright. Todas las medidas van en milímetros."""
import base64, math, os, subprocess, tempfile
import cv2, numpy as np
from objetos import OBJETOS, avion, planisferio, silueta_avion, B, C, K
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

def vectorial(nombre, arte, w, h, cierre, halo, silueta=None):
    """silueta: dibujo que define el contorno, si no es el arte completo."""
    f = os.path.join(tmp, 'v.png')
    shot(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">{silueta or arte}</svg>', f, w, h, E)
    return Sticker(nombre, arte, w, h, cv2.imread(f, -1)[..., 3], cierre, halo)

# ---------- rutas: puntos + produccion/avion.svg, con la proporción de instagram/post-1-presentacion.png ----------
AV = 7.4; U = AV/46                      # avión de 46 px -> 7,4 mm; el resto sigue la misma escala
def corazon(t, ini=0., fin=1.):
    a = pi+2*pi*(ini+t*(fin-ini)); return (16*math.sin(a)**3, -(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a)))
def ruta(nombre, forma, f, w, h, dy=0, paso=20):
    """Ruta f(t) de w x h mm dentro de un sticker en forma de 'corazon' o 'circulo'."""
    c = np.array([22., 22.])
    if forma == 'circulo': base = f'<circle cx="22" cy="22" r="14.8" fill="{B}"/>'
    else:
        z = np.array([corazon(x) for x in np.linspace(0, 1, 200)]); z -= (z.max(0)+z.min(0))/2
        base = f'<path d="{camino(z*31.5/32+c)}" fill="{B}"/>'
    p = np.array([f(x) for x in np.linspace(0, 1, 4000)], float); p -= (p.max(0)+p.min(0))/2
    p = p*min(w/np.ptp(p[:, 0]), h/np.ptp(p[:, 1]))+c+[-1.6, dy]
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    en = lambda s: np.array([np.interp(s, L, p[:, i]) for i in (0, 1)])
    fin = L[-1]; pts = []
    for s in np.arange(fin-46*U, -.01, -paso*U):
        if all(np.hypot(*(en(s)-q)) > 11*U for q in pts): pts.append(en(s))   # sin puntos encimados en los cruces
    o = ''.join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{3*U:.2f}" fill="{K}"/>' for x, y in pts)
    d = en(fin)-en(fin-1.5); q = en(fin)
    return vectorial(nombre, base+o+avion(q[0], q[1], AV, K, math.degrees(math.atan2(d[1], d[0]))), 44, 44, 1, True, base)
pi = math.pi
def rulo(t):
    a = -.75+t*(2*pi+1.5); return (.24*a+math.sin(a), -(1-math.cos(a)))
def espiral(t):
    a = math.sqrt(t)*3.6*pi+.5; r = .12+.88*math.sqrt(t); return (r*math.cos(a), r*math.sin(a))
RUTAS = [('rulo', 'circulo', rulo, 24, 21, -.5, 17),
         ('arco', 'corazon', lambda t: (t*2-1, -.5*(t*2-1)**2-.1*t), 23, 10, -2, 18),   # hacia arriba, como una sonrisa
         ('corazon', 'corazon', lambda t: corazon(t, .03, .82), 24, 22, -.6, 17),
         ('espiral', 'circulo', espiral, 23.5, 23.5, 0, 17),
         ('onda', 'circulo', lambda t: (t*2.5*pi, -1.6*math.sin(t*2.5*pi)), 24, 14, 0, 18),
         ('despegue', 'corazon', lambda t: (t*2.4, -1.5*t**2.2), 23, 15, -2.5, 18)]

# ---------- frases ----------
def frase(nombre, d, fondo, tinta, lineas, extra=''):
    """Sello redondo de d mm. lineas: (texto, y, tamaño, tipografía, color)."""
    r = d/2; t = ''.join(f'<text x="{r}" y="{y}" text-anchor="middle" font-family="{ff}" font-size="{z}" fill="{co}">{tx}</text>' for tx, y, z, ff, co in lineas)
    return vectorial(nombre, f'<circle cx="{r}" cy="{r}" r="{r-.1}" fill="{fondo}"/><circle cx="{r}" cy="{r}" r="{r-1.3}" fill="none" stroke="{tinta}" stroke-width=".45"/>{t}{extra}', d, d, 1, d > 40)
SH, TI, BE = 'Shrikhand', 'Titan One', 'Bebas Neue'
O = '#4E5A3C'
def arco_avion(cx, y, ancho, sube, av):
    """Línea de puntos en arco con el avión, para acompañar una frase."""
    u = av/46; pts = [(cx-ancho/2+ancho*k/200, y-sube*(1-(k/100-1)**2)) for k in range(201)]; o = ''; ac = 0
    fin = sum(math.dist(a, b) for a, b in zip(pts, pts[1:])); prox = 0
    for a, b in zip(pts, pts[1:]):
        if ac >= prox and ac < fin-44*u: o += f'<circle cx="{a[0]:.2f}" cy="{a[1]:.2f}" r="{3*u:.2f}" fill="{K}"/>'; prox += 18*u
        ac += math.dist(a, b)
    (x1, y1), (x2, y2) = pts[-4], pts[-1]
    return o+avion(x2, y2, av, K, math.degrees(math.atan2(y2-y1, x2-x1)))
def miga_del_logo(cx, y, ancho):
    """Solo la palabra MIGA del logo, con su textura y la mordida."""
    i = logo_transparente(); llenas = (i[..., 3] > 80).any(1)
    corte = np.where(~llenas[:len(llenas)//2])[0].max()+1      # franja vacía entre "vuelta a la" y MIGA
    i = i[corte:]; return f'<image href="{uri(i)}" x="{cx-ancho/2}" y="{y}" width="{ancho}" height="{ancho*i.shape[0]/i.shape[1]:.2f}"/>'
def frases():
    return (frase('vuelta-al-mundo', 54, B, K, [('Dame la mano', 21.8, 5.7, SH, C), ('y vamos a darle', 27.6, 4.3, SH, C), ('la vuelta', 35.4, 7.6, TI, K), ('al mundo', 43, 7.2, TI, K)], arco_avion(27, 10.6, 22, -4, 7)),
            frase('hoy-brasil', 31, O, C, [('HOY', 8.4, 3.6, BE, C), ('Brasil,', 14.2, 6.1, SH, C), ('MAÑANA', 18.9, 3.6, BE, C), ('el resumen', 23.3, 3.4, SH, C)]),
            frase('de-mendoza', 31, '#9A5A35', C, [('DE', 8, 3.6, BE, C), ('Mendoza', 13.6, 4.9, SH, C), ('al mundo', 19.2, 4.6, TI, C), ('SIN ESCALAS', 24.2, 3.8, BE, C)]),
            frase('viajo-liviano', 31, O, C, [('VIAJO', 8.6, 3.8, BE, C), ('liviano,', 14.2, 5.5, SH, C), ('COMO', 19, 3.8, BE, C), ('pesado', 24.2, 4.7, TI, C)]),
            frase('its-miga', 31, B, K, [('IT’S', 9.3, 4.4, BE, C), ('I’m in love', 23, 3.7, SH, C)], miga_del_logo(15.5, 10.7, 22.5)),
            frase('mas-sellos', 31, B, C, [('MÁS', 8.6, 3.8, BE, K), ('sellos,', 14.2, 5.9, SH, C), ('MENOS', 19, 3.8, BE, K), ('dramas', 24, 4.7, SH, C)]))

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
    f1, f2, f3, f4, f5, f6 = frases()
    filas = [[P('saludando'), P('pensando', 54), P('guino', 53), (R[1], R[0])],
             [P('alegre'), (R[2], R[3]), P('sorprendido', 54), P('viajero')],
             [(R[5], R[4]), P('enamorado', 57), P('senalando', 54), f1]]
    y = Y0+FIL*CH+5.2
    for fila in filas:
        cel = [c if isinstance(c, tuple) else (c,) for c in fila]
        # las dos rutas de cada fila van en diagonal, una arriba y otra abajo
        an = [c[0].w if len(c) == 1 else c[0].w+29 for c in cel]
        alto = max(c[0].alto if len(c) == 1 else c[0].alto+30 for c in cel)
        hueco = (AN-sum(an))/(len(cel)-1); print('fila', round(y, 1), 'alto', round(alto, 1), 'hueco', round(hueco, 2))
        x = X0
        for c, a in zip(cel, an):
            lugares = [(x, y+(alto-c[0].alto)/2)] if len(c) == 1 else [(x, y), (x+a-c[1].w, y+alto-c[1].alto)]
            for s, (sx, sy) in zip(c, lugares): sv.append(s.svg(sx, sy)); puestos.append(s)
            x += a+hueco
        y += alto+1
    # objetos
    cambios = {'mapa': vectorial('avion', f'<g transform="scale(.32)">{silueta_avion}</g>', 32, 32, 7, False),
              'globo': vectorial('planisferio', f'<g transform="scale(.32)">{planisferio}</g>', 48, 25.6, 4, False),
              'mochila': f4, 'brujula': f2, 'pasaje': f5, 'carpa': f3, 'anteojos': f6}
    ob = [cambios.get(n) or vectorial(n, f'<g transform="scale(.32)">{d}</g>', 32, 32, 4, False) for n, d in OBJETOS.items()]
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
