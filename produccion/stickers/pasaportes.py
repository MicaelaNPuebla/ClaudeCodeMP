#!/usr/bin/env python3
"""Hoja A3 apaisada con 20 pasaportes en blanco: python3 pasaportes.py -> ../../piezas/pasaportes-a3.pdf y .png
Diseño: componente EtiquetaPasaporte del sistema de diseño. Cada uno mide 10 x 5,5 cm."""
import math, os, subprocess
from objetos import avion, B, V, C, K
AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, X0, Y0, COL, FIL = 100, 55, 10, 11, 4, 5
ESC = W*96/25.4/420                      # el diseño está hecho en 420 px de ancho
# Las filas pares van cabeza abajo: así se juntan crema con crema y banda con banda,
# y un corte un poco desviado no deja un filo de otro color.
COLOR = [B, V, V, B, B]

def ruta():
    """Ruta de puntos que sube, con el avión de la marca."""
    pts = [(8+54*t/40, 34-22*(t/40)**1.8) for t in range(41)]
    o = ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.5" fill="{B}"/>' for x, y in pts[0:30:4])
    (a, b), (c, d) = pts[-6], pts[-3]
    return f'<svg width="72" height="42" viewBox="0 0 72 42">{o}{avion(c, d, 18, B, math.degrees(math.atan2(d-b, c-a)))}</svg>'

def pasaporte(fila, col):
    giro = 'rotate(180deg)' if fila % 2 else ''
    return f'''<div class="pos" style="left:{X0+col*W}mm;top:{Y0+fila*H}mm;transform:{giro}"><div class="tk">
<div class="main"><div class="band" style="background:{COLOR[fila]}"><img src="../personaje/personaje-saludando.png"><span>Gracias por tu compra,<br>¡que lo disfrutes!</span></div>
<div class="f"><div><div class="l">DESTINO</div><div class="w"></div></div><div><div class="l">TAMAÑO</div><div class="w"></div></div>
<div class="dos"><div class="l">RELLENO</div><div class="w2 a"></div><div class="w2"></div></div>
<div class="dos fechas"><div><div class="l">ELABORADO</div><div class="w2"></div></div><div><div class="l">CONSUMIR ANTES</div><div class="d"><div class="w2"></div>en heladera</div></div></div></div></div>
<div class="stub"><span>ESCALA</span><div class="nb"></div>{ruta()}</div></div></div>'''

marcas = ''
for c in range(COL+1): marcas += f'M{X0+c*W} {Y0-5}v4M{X0+c*W} {Y0+FIL*H+1}v4'
for r in range(FIL+1): marcas += f'M{X0-5} {Y0+r*H}h4M{X0+COL*W+1} {Y0+r*H}h4'
cruces = ''.join(f'M{X0+c*W-1.5} {Y0+r*H}h3M{X0+c*W} {Y0+r*H-1.5}v3' for c in range(1, COL) for r in range(1, FIL))
html = f'''<!DOCTYPE html><meta charset="utf-8"><link rel="stylesheet" href="brand.css"><style>
@page{{size:420mm 297mm;margin:0}}html,body{{margin:0;padding:0;background:#fff;display:block}}
.hoja{{position:relative;width:420mm;height:297mm;overflow:hidden}}
.pos{{position:absolute;width:{W}mm;height:{H}mm;overflow:hidden;background:{C}}}
.tk{{display:flex;width:420px;height:231px;transform:scale({ESC:.5f});transform-origin:0 0;color:{V}}}
.main{{flex:1;display:flex;flex-direction:column}}
.band{{height:50px;display:flex;align-items:center;gap:10px;padding:0 16px;color:{C}}}
.band img{{height:44px}}.band span{{font:400 17px/1.1 "Bebas Neue";letter-spacing:.06em}}
.f{{padding:8px 14px 0 16px;display:grid;grid-template-columns:1.35fr 1fr;gap:7px 14px}}.dos{{grid-column:1/3}}.fechas{{display:grid;grid-template-columns:1fr 1.7fr;gap:14px}}
.l{{font:400 14px/1 "Bebas Neue";letter-spacing:.08em;color:#9A5A35}}
.w{{height:27px;border-bottom:1.6px solid {K}}}.w2{{height:24px;border-bottom:1.6px solid {K}}}.w2.a{{height:21px}}
.d{{display:flex;align-items:flex-end;gap:5px;font:400 11px/1 "Courier Prime";white-space:nowrap}}.d .w2{{flex:1}}
.stub{{width:92px;border-left:3px dashed {K};display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px}}
.stub span{{font:400 15px/1 "Bebas Neue";letter-spacing:.1em}}.nb{{width:58px;height:50px;border:2px solid {K};border-radius:8px}}
svg.m{{position:absolute;left:0;top:0}}.pie{{position:absolute;left:32mm;top:292mm;font:400 2.9mm/1 "DM Sans";color:#555}}
</style><div class="hoja">{''.join(pasaporte(r, c) for r in range(FIL) for c in range(COL))}
<svg class="m" width="420mm" height="297mm" viewBox="0 0 420 297"><path d="{marcas}" stroke="#555" stroke-width=".2"/><path d="{cruces}" stroke="#9A5A35" stroke-width=".2"/></svg>
<div class="pie">Imprimir al 100 %, sin "ajustar a la página": cada pasaporte tiene que medir 10 cm de ancho.</div></div>'''
f = os.path.join(AQUI, '..', '.pasaportes-tmp.html'); open(f, 'w').write(html)
base = os.path.join(AQUI, '..', '..', 'piezas', 'pasaportes-a3')
for ext, k in (('.pdf', ''), ('.png', '6')):
    subprocess.run(['node', os.path.join(AQUI, 'shot.js'), f, base+ext, '420', '297', k], check=True)
os.remove(f)
