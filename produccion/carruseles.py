# Arma carruseles.html: tres carruseles de 4 placas (1080 x 1350) sobre el porqué de cada relleno.
# Uso: python3 carruseles.py && node carruseles.js   -> ../instagram/rellenos/
AVION = 'M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z'
RUTA = f'''<svg class="r" viewBox="0 0 1080 1350"><g transform="translate(0 65)"><path d="M40 70 Q525 -18 956 54" fill="none" stroke="var(--kr)" stroke-width="6" stroke-linecap="round" stroke-dasharray="0.1 20"/><path transform="translate(998 62) rotate(100) scale(2.3) translate(-11.5 -12)" d="{AVION}" fill="var(--kr)"/></g></svg>'''
LOGO = '<div class="marca" style="--marca:600px;left:240px;top:165px"><img src="logo-centrado.png"><div class="frase">Un viaje de sabores en cada porción</div></div>'

PAISES = [
    dict(k='ve', id='venezuela', n='Venezuela', preg='¿Por qué lleva pollo y palta?',
         tit='Una arepa<br>con corona',
         hist=[('1955', 'La venezolana Susana Duijm gana Miss Mundo.'),
               ('El homenaje', 'Los hermanos Álvarez le dedican una arepa en su local de Caracas.'),
               ('El nombre', '“Reina” por la corona. “Pepiada” se le decía entonces a una mujer con curvas.')],
         ing=[('Pollo', 'Desmenuzado, es la base de la reina pepiada.'),
              ('Palta', 'Allá le dicen aguacate. Le da el color y la cremosidad.'),
              ('Mayonesa', 'Une el pollo con la palta, como en la receta venezolana.'),
              ('Salsa tártara', 'Este toque es nuestro: no es parte de la receta clásica.')],
         fin='¿Arepa o<br>pan de miga?', pj='enamorado'),
    dict(k='us', id='estados-unidos', n='Estados Unidos', preg='¿Por qué lleva bacon y barbacoa?',
         tit='Dos clásicos<br>en una torta',
         hist=[('El BLT', 'Un sándwich con nombre de iniciales: bacon, lettuce, tomato. Panceta, lechuga y tomate.'),
               ('Su momento', 'Se hizo popular después de la Segunda Guerra, con la expansión de los supermercados.'),
               ('La barbacoa', 'La palabra viene de los taínos, un pueblo del Caribe. La tradición creció con cocineros indígenas y afroamericanos.')],
         ing=[('Bacon', 'La B del BLT. Le da lo crocante y lo ahumado.'),
              ('Lechuga y tomate', 'La L y la T. Aportan lo fresco.'),
              ('Pollo BBQ', 'El guiño a la barbacoa, dulce y ahumada.'),
              ('Salsa cheddar', 'El cheddar nació en Inglaterra, pero ya es un clásico de la hamburguesa.')],
         fin='¿Equipo bacon<br>o equipo cheddar?', pj='guino'),
    dict(k='br', id='brasil', n='Brasil', preg='¿Por qué lleva papas pay?',
         tit='Allá también hay<br>torta de miga',
         hist=[('Torta salgada', 'Así le dicen en Río y en Minas Gerais: capas de pan de molde con un relleno cremoso.'),
               ('Receta de abuela', 'Un clásico casero que muchos recuerdan de los 90. Hoy se ve menos.'),
               ('Su sello', 'Muchas versiones llevan pollo adentro y papas pay arriba. De ahí salió la nuestra.')],
         ing=[('Pollo', 'Es la carne más consumida en Brasil: 46,7 kg por persona en 2025.'),
              ('Queso crema', 'Este toque es nuestro: allá lo más común es la mayonesa.'),
              ('Choclo y aceitunas', 'Acompañan al pollo en muchas tortas saladas caseras.'),
              ('Papas pay', 'Allá son batata palha. Van con el estrogonofe y hasta en el pancho.')],
         fin='¿Papas pay<br>arriba de todo?', pj='alegre'),
]

ESTILO = '''html,body{margin:0;padding:0;display:block}
.x{position:relative;overflow:hidden;width:1080px;height:1350px;font-family:"DM Sans",sans-serif}
.bo{background:var(--bo);color:var(--cr)}.cr{background:var(--cr);color:var(--vi)}
.x>*{position:absolute}.c{left:0;right:0;text-align:center}.x svg.r{inset:0;width:100%;height:100%}
.kick{font:400 44px "Bebas Neue";letter-spacing:.14em;color:var(--kr)}.cr .kick{color:var(--ca)}
.t{font:400 96px/1.05 "Titan One"}.cr .t{color:var(--bo)}
.fila{left:0;right:0;top:505px;height:120px;display:flex;justify-content:center;align-items:center;gap:34px}
.fila b{font-family:"Titan One";font-weight:400;line-height:1;white-space:nowrap}
.fl{width:126px;height:84px;object-fit:cover}
.torta{width:800px;left:140px;top:655px}.preg{top:1125px;font:400 54px Shrikhand}
.col{left:100px;right:100px;bottom:90px;display:flex;flex-direction:column;justify-content:space-evenly}
.col h3{margin:0 0 8px;font:400 64px/1 "Bebas Neue";letter-spacing:.03em}.col p{margin:0;font:400 40px/1.32 "DM Sans"}
.hi h3{color:var(--ca)}.i{border-left:8px solid var(--kr);padding-left:36px}.i h3{color:var(--kr)}
.pj2{height:430px;left:50%;transform:translateX(-50%);top:725px}'''


def items(clase, lista):
    return ''.join(f'<div class="{clase}"><h3>{a}</h3><p>{b}</p></div>' for a, b in lista)


cuerpo = ''
for p in PAISES:
    i, n = p['id'], p['n']
    bandera = f'<img class="fl" src="banderas/{p["k"]}.svg">'
    letra = 78 if len(n) > 10 else 104
    cuerpo += f'''
<div class="x bo" id="{i}-1">{RUTA}{LOGO}
<div class="fila">{bandera}<b style="font-size:{letra}px">{n}</b>{bandera}</div>
<img class="torta" src="torta-{p['k']}.png">
<div class="c preg">{p['preg']}</div>
<div class="c kick" style="top:1262px;font-size:34px">Deslizá y te contamos</div></div>
<div class="x cr" id="{i}-2"><div class="c kick" style="top:84px">La historia</div>
<div class="c t" style="top:146px">{p['tit']}</div>
<div class="col" style="top:400px">{items('hi', p['hist'])}</div></div>
<div class="x bo" id="{i}-3"><div class="c kick" style="top:84px">Ingrediente por ingrediente</div>
<div class="c t" style="top:146px">¿Por qué lleva…?</div>
<div class="col" style="top:300px">{items('i', p['ing'])}</div></div>
<div class="x bo" id="{i}-4">{RUTA}{LOGO}
<div class="c t" style="top:510px;font-size:84px">{p['fin']}</div>
<img class="pj2" src="../personaje/personaje-{p['pj']}.png">
<div class="c" style="top:1185px;font:500 38px 'DM Sans'">Contanos en los comentarios</div>
<div class="c kick" style="top:1262px;font-size:34px">Seguinos: se viene el próximo destino</div></div>'''

with open('carruseles.html', 'w') as f:
    f.write('<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><link rel="stylesheet" href="brand.css"><style>' + ESTILO + '</style></head><body>' + cuerpo + '</body></html>')
