import sys
# Uso: python3 gen_reel.py [anio-nuevo]. Sin argumento, arma la versión de Nochebuena.
ANIO_NUEVO='anio-nuevo' in sys.argv
ARRIBA='Tortas de miga para Año Nuevo' if ANIO_NUEVO else 'Tortas de miga para Navidad y Año Nuevo'
CIERRE='el 29/12' if ANIO_NUEVO else 'el 22/12'
ENTREGA='Tortas de miga para Año Nuevo<br>Entrega 31/12' if ANIO_NUEVO else 'Tortas de miga para Nochebuena y Año Nuevo'
countries=[('ar','Argentina','Jamón, queso, huevo, tomate, lechuga y mayonesa','16.000','30.000','40.000','bo'),
('ve','Venezuela','Estilo reina pepiada: pollo, palta y mayonesa, con un toque de salsa tártara','14.500','28.000','36.500','cr'),
('us','Estados Unidos','Bacon, pollo BBQ, tomate, lechuga y salsa cheddar','17.500','34.000','45.500','bo'),
('br','Brasil','Pollo con queso crema, choclo y aceitunas, con papas pay','17.500','36.000','48.500','cr')]
# Tiempos en segundos: cuánto queda cada escena en pantalla. Suman 30 s (T1 + 2.2 + 4 × D + DB + DF)
T1=3.4      # logo
T0=T1+2.2   # "4 destinos"
D=3.6       # cada país
DB=4.6      # Vuelta al mundo
DF=5.4      # cierre
def a(name,dur,delay,ease='cubic-bezier(.2,.8,.2,1)',extra='both'):
    return f'animation:{name} {dur}s {ease} {delay:.2f}s {extra};'
def bandera(k,t,lado):
    # Bandera flameando: tiras verticales que suben y bajan con desfase; se mueven más lejos del mástil
    n,W,H=50,150,100; w=W/n
    tiras=''.join(f'<i style="left:{j*w:g}px;width:{w+.6:g}px;background-image:url(banderas/{k}.svg);background-size:{W}px {H}px;background-position:-{j*w:g}px 0;--a:{1+9*(j/n)**.8:.2f}px;animation:onda 1.6s linear {-1.6+1.6*j/n*1.15-1.6:.3f}s infinite"><u style="animation:luz 1.6s linear {-1.6+1.6*j/n*1.15-1.6:.3f}s infinite"></u></i>' for j in range(n))
    return f'<div class="flag" style="{lado}:34px;{a("up",.6,t+.2)}">{tiras}</div>'
def precios(p,m,g,color):
    return ''.join(f'<div><span style="color:{color}">{t}</span><b>${v}</b></div>' for t,v in (('Pequeña',p),('Mediana',m),('Grande',g)))
scenes=''
for i,(k,n,d,p,m,g,bg) in enumerate(countries):
    t=T0+i*D
    fg='var(--cr)' if bg=='bo' else 'var(--vi)'
    rt='var(--kr)' if bg=='bo' else 'var(--ca)'
    st='var(--cr)' if bg=='bo' else 'var(--bo)'
    lab='var(--kr)' if bg=='bo' else 'var(--ca)'
    scenes+=f'''<section style="background:var(--{bg});color:{fg};{a('wipe',.55,t,'cubic-bezier(.7,0,.3,1)')}">
<svg viewBox="0 0 1080 1920" class="full"><path d="M-40 330 Q540 130 640 455" fill="none" stroke="{rt}" stroke-width="10" stroke-linecap="round" stroke-dasharray="0.1 30" style="{a('draw',1.2,t+.2,'ease-out')}" pathLength="1000"/></svg>
<div class="stamp" style="color:{st};{a('stamp',.45,t+.35,'cubic-bezier(.3,1.6,.5,1)')}">PRÓXIMO<br>DESTINO</div>
{bandera(k,t,'left')}{bandera(k,t,'right')}
<div class="name" style="color:{st};{a('up',.45,t+.15)}"><span>{n.replace(' ','<br>')}</span></div>
<img class="torta" src="torta-{k}.png" style="{a('slideR',.6,t+.2)}">
<div class="fill" style="{a('up',.45,t+.35)}">{d}</div>
<div class="price" style="{a('up',.45,t+.5)}">{precios(p,m,g,lab)}</div>
</section>
'''
tb=T0+4*D   # bandeja
te=tb+DB   # end scene
total=round(te+DF,3)
html=f'''<!DOCTYPE html><html><head><meta charset="utf-8"><link rel="stylesheet" href="brand.css"><style>
html,body{{margin:0;padding:0;display:block;width:1080px;height:1920px;overflow:hidden;background:var(--bo)}}
section{{position:absolute;inset:0;overflow:hidden;font-family:"DM Sans",sans-serif}}
.full{{position:absolute;inset:0}}
.c{{position:absolute;left:0;right:0;text-align:center}}
.kick{{font:400 46px "Bebas Neue";letter-spacing:.16em;color:var(--kr)}}
.stamp{{position:absolute;right:90px;top:250px;width:230px;height:230px;border:8px solid currentColor;border-radius:50%;display:grid;place-items:center;text-align:center;font:400 34px/1.1 "Titan One";transform:rotate(-12deg)}}
.name{{position:absolute;left:195px;right:195px;top:486px;height:230px;display:grid;place-items:center;text-align:center;font:400 106px/1 "Titan One"}}
.flag{{position:absolute;top:548px;width:150px;height:100px}}
.flag::before{{content:"";position:absolute;left:-7px;top:-10px;width:7px;height:165px;border-radius:4px;background:var(--kr)}}
.flag i{{position:absolute;top:0;height:100px}}
.flag u{{position:absolute;inset:0;background:#000}}
.torta{{position:absolute;left:90px;width:900px;top:720px}}
.fill{{position:absolute;left:70px;right:70px;text-wrap:balance;top:1230px;text-align:center;font:500 46px/1.3 "DM Sans"}}
.price{{position:absolute;left:0;right:0;top:1430px;display:flex;justify-content:center;gap:52px}}
.price div{{text-align:center}}
.price span{{display:block;font:400 48px/1 "Bebas Neue";letter-spacing:.06em}}
.price b{{display:block;font:700 62px/1.1 "Courier Prime"}}
.pjx{{position:absolute}}
@keyframes up{{from{{transform:translateY(90px);opacity:0}}to{{transform:none;opacity:1}}}}
@keyframes pop{{0%{{transform:scale(.2);opacity:0}}70%{{transform:scale(1.08);opacity:1}}100%{{transform:scale(1)}}}}
@keyframes slideR{{from{{transform:translateX(120%) rotate(8deg)}}to{{transform:none}}}}
@keyframes slideL{{from{{transform:translateX(-140%)}}to{{transform:none}}}}
@keyframes wipe{{from{{clip-path:inset(0 0 0 100%)}}to{{clip-path:inset(0 0 0 0)}}}}
@keyframes onda{{0%{{transform:translateY(calc(var(--a)*-0.000))}}6.25%{{transform:translateY(calc(var(--a)*-0.383))}}12.5%{{transform:translateY(calc(var(--a)*-0.707))}}18.75%{{transform:translateY(calc(var(--a)*-0.924))}}25%{{transform:translateY(calc(var(--a)*-1.000))}}31.25%{{transform:translateY(calc(var(--a)*-0.924))}}37.5%{{transform:translateY(calc(var(--a)*-0.707))}}43.75%{{transform:translateY(calc(var(--a)*-0.383))}}50%{{transform:translateY(calc(var(--a)*-0.000))}}56.25%{{transform:translateY(calc(var(--a)*0.383))}}62.5%{{transform:translateY(calc(var(--a)*0.707))}}68.75%{{transform:translateY(calc(var(--a)*0.924))}}75%{{transform:translateY(calc(var(--a)*1.000))}}81.25%{{transform:translateY(calc(var(--a)*0.924))}}87.5%{{transform:translateY(calc(var(--a)*0.707))}}93.75%{{transform:translateY(calc(var(--a)*0.383))}}100%{{transform:translateY(calc(var(--a)*0.000))}}}}
@keyframes luz{{0%{{opacity:0.000}}6.25%{{opacity:0.010}}12.5%{{opacity:0.038}}18.75%{{opacity:0.080}}25%{{opacity:0.130}}31.25%{{opacity:0.180}}37.5%{{opacity:0.222}}43.75%{{opacity:0.250}}50%{{opacity:0.260}}56.25%{{opacity:0.250}}62.5%{{opacity:0.222}}68.75%{{opacity:0.180}}75%{{opacity:0.130}}81.25%{{opacity:0.080}}87.5%{{opacity:0.038}}93.75%{{opacity:0.010}}100%{{opacity:0.000}}}}
@keyframes wipeL{{from{{clip-path:inset(-20px 100% -20px -20px)}}to{{clip-path:inset(-20px -20px -20px -20px)}}}}
@keyframes draw{{from{{stroke-dashoffset:1000;opacity:0}}5%{{opacity:1}}to{{stroke-dashoffset:0;opacity:1}}}}
@keyframes stamp{{from{{transform:scale(2.6) rotate(-40deg);opacity:0}}to{{transform:rotate(-12deg);opacity:1}}}}
@keyframes bob{{0%,100%{{transform:translateY(0) rotate(-2deg)}}50%{{transform:translateY(-18px) rotate(2deg)}}}}
@keyframes rise{{from{{transform:translateY(900px)}}to{{transform:none}}}}
@keyframes walk{{from{{transform:translateX(-900px)}}to{{transform:none}}}}
@keyframes fly{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes pulse{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.06)}}}}
</style></head><body>
<!-- S1 logo -->
<section style="background:var(--bo)">
<svg viewBox="0 0 1080 1920" class="full"><path d="M40 380 Q525 292 956 364" fill="none" stroke="var(--kr)" stroke-width="6" stroke-linecap="round" stroke-dasharray="0.1 20" style="{a('wipeL',1.4,.1,'ease-out')}"/></svg>
<svg class="pjx" width="55" height="55" viewBox="0 0 24 24" style="left:0;top:0;offset-path:path('M40 380 Q540 285 998 372');offset-rotate:auto;{a('fly',1.5,.1,'ease-out')}"><path transform="rotate(90 12 12)" d="M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z" fill="var(--kr)"/></svg>
<div class="marca" style="--marca:960px;left:60px;top:500px;{a('pop',.7,.3)}"><img src="logo-centrado.png"><div class="frase" style="{a('up',.5,.8)}">Un viaje de sabores en cada porción</div></div>
<div class="c kick" style="top:1010px;{a('up',.5,1.05)}">{ARRIBA}</div>
<img src="../personaje/personaje-saludando.png" style="position:absolute;left:225px;top:1150px;height:550px;{a('rise',.7,1.0)}">
</section>
<!-- S2 transition: boarding -->
<section style="background:var(--cr);color:var(--bo);{a('wipe',.55,T1,'cubic-bezier(.7,0,.3,1)')}">
<div class="c" style="top:420px;font:400 64px Bebas Neue;letter-spacing:.14em;color:var(--ca);{a('up',.5,T1+.3)}">Pasaporte de sabores</div>
<div class="c" style="top:520px;font:400 150px/1 'Titan One';color:var(--bo);{a('pop',.6,T1+.45)}">4 destinos</div>
<div class="c" style="top:700px;font:400 60px Shrikhand;color:var(--vi);{a('up',.5,T1+.7)}">¿A dónde viajamos?</div>
<img src="../personaje/personaje-viajero.png" style="position:absolute;left:250px;top:880px;height:620px;{a('walk',.9,T1+.5)}">
</section>
{scenes}
<!-- bandeja -->
<section style="background:var(--cr);color:var(--vi);{a('wipe',.55,tb,'cubic-bezier(.7,0,.3,1)')}">
<div class="c" style="top:300px;font:400 56px Bebas Neue;letter-spacing:.14em;color:var(--ca);{a('up',.5,tb+.2)}">¿No te decidís?</div>
<div class="c" style="top:380px;font:400 120px/1.02 'Titan One';color:var(--bo);{a('pop',.6,tb+.3)}">Vuelta<br>al mundo</div>
<div class="c" style="top:650px;font:500 46px 'DM Sans';{a('up',.5,tb+.45)}">Combiná países en una misma torta</div>
<img src="torta-ar.png" style="position:absolute;left:60px;top:760px;width:470px;{a('pop',.5,tb+.5)}">
<img src="torta-ve.png" style="position:absolute;left:550px;top:760px;width:470px;{a('pop',.5,tb+.6)}">
<img src="torta-us.png" style="position:absolute;left:60px;top:1020px;width:470px;{a('pop',.5,tb+.7)}">
<img src="torta-br.png" style="position:absolute;left:550px;top:1020px;width:470px;{a('pop',.5,tb+.8)}">
<div class="price" style="top:1290px;{a('up',.6,tb+.7)}">{precios('16.500','32.000','42.500','var(--ca)')}</div>
<div class="c" style="top:1428px;font:500 38px 'DM Sans';{a('up',.6,tb+.85)}">Pequeña: hasta 2 países · Mediana y grande: 2 o más</div>
<img src="../personaje/personaje-senalando.png" style="position:absolute;left:405px;top:1500px;height:326px;{a('rise',.6,tb+.9)}">
</section>
<!-- end -->
<section style="background:var(--bo);color:var(--cr);{a('wipe',.55,te,'cubic-bezier(.7,0,.3,1)')}">
<img src="logo-centrado.png" style="position:absolute;left:40px;width:1000px;top:190px;{a('pop',.7,te+.2)}">
<div class="c" style="top:672px;font:400 62px/1.1 'Titan One';{a('up',.6,te+.5)}">Pedidos hasta {CIERRE}</div>
<div class="c" style="top:762px;font:500 38px/1.35 'DM Sans';padding:0 100px;{a('up',.6,te+.7)}">{ENTREGA}</div>
<div class="c" style="top:920px;{a('pop',.5,te+1)}"><span style="display:inline-block;font:400 46px 'Bebas Neue';letter-spacing:.1em;color:var(--bo);background:var(--kr);padding:14px 40px 8px;border-radius:999px;{a('pulse',1.6,te+2,'ease-in-out','infinite')}">Pedí la tuya por mensaje</span></div>
<img src="../personaje/personaje-guino.png" style="position:absolute;left:350px;top:1050px;height:384px;{a('rise',.6,te+1.1)}">
<div class="c" style="top:1462px;font:400 40px Shrikhand;color:var(--kr);{a('up',.5,te+1.4)}">Cupos limitados</div>
</section>
<script>window.TOTAL={total};</script>
</body></html>'''
open('reel.html','w').write(html)
print('total',total)
