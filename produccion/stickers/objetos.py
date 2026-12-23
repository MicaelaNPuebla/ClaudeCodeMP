"""Objetos de viaje para la plancha de stickers. Cada uno es un SVG en una caja de 100 x 100."""
B, V, C, K, N, O = '#6B1424', '#3F0E14', '#F4EADB', '#D4B896', '#9A5A35', '#4E5A3C'
O2, B2, K2, R, W, AZ = '#6C7B52', '#8E2338', '#E6D2B5', '#C2352B', '#FFFDF8', '#8FB4C2'
AVION = 'M21 16v-2l-8-5V3.5c0-.83-.67-1.5-1.5-1.5S10 2.67 10 3.5V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z'
S = f'stroke="{V}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"'
def luz(d, o=.35, w=2.6):
    return f'<path d="{d}" fill="none" stroke="{W}" stroke-opacity="{o}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
def avion(cx, cy, largo, color, giro=0):
    k = largo / 20
    return f'<path transform="translate({cx} {cy}) rotate({giro}) scale({k}) rotate(90) translate(-12 -12)" d="{AVION}" fill="{color}"/>'

mochila = f'''<path d="M38 18C38 3 62 3 62 18" fill="none" stroke="{V}" stroke-width="7.6" stroke-linecap="round"/>
<path d="M38 18C38 3 62 3 62 18" fill="none" stroke="{O2}" stroke-width="2.8" stroke-linecap="round"/>
<rect x="9" y="50" width="16" height="33" rx="7" fill="{O}" {S}/><rect x="75" y="50" width="16" height="33" rx="7" fill="{O}" {S}/>
<path d="M20 42C20 22 32 15 50 15S80 22 80 42V84Q80 95 69 95H31Q20 95 20 84Z" fill="{O2}" {S}/>
<path d="M20 45C20 22 32 15 50 15S80 22 80 45Q80 51 73 51H27Q20 51 20 45Z" fill="{O}" {S}/>
<rect x="29" y="61" width="42" height="27" rx="6" fill="{O}" {S}/><path d="M29 71H71" {S}/>
<rect x="33" y="43" width="7" height="19" rx="2" fill="{N}" {S}/><rect x="60" y="43" width="7" height="19" rx="2" fill="{N}" {S}/>
<circle cx="50" cy="73" r="3.6" fill="{K}" {S}/>{luz("M28 37C29 28 35 23 43 22")}'''

valija = f'''<path d="M37 24V8Q37 5 40 5H60Q63 5 63 8V24" fill="none" stroke="{V}" stroke-width="7.6" stroke-linejoin="round"/>
<path d="M37 24V8Q37 5 40 5H60Q63 5 63 8V24" fill="none" stroke="{K}" stroke-width="2.6"/>
<circle cx="31" cy="92" r="5" fill="{V}"/><circle cx="69" cy="92" r="5" fill="{V}"/>
<rect x="17" y="22" width="66" height="67" rx="10" fill="{B}" {S}/>
<path d="M30 23V88M70 23V88" stroke="{V}" stroke-width="2.6"/><path d="M26 23V88M74 23V88" stroke="{B2}" stroke-width="3"/>
<rect x="44" y="17" width="12" height="9" rx="2.5" fill="{K}" {S}/>
<circle cx="50" cy="45" r="13" fill="{C}" {S}/>{avion(50,45,17,B,-35)}
<rect x="38" y="66" width="24" height="12" rx="3" fill="{K}" {S}/><path d="M43 72H57" stroke="{V}" stroke-width="2" stroke-linecap="round"/>'''

pasaporte = f'''<g transform="rotate(-7 50 50)"><path d="M27 9H77Q83 9 83 15V88Q83 94 77 94H27Z" fill="{C}" {S}/>
<path d="M24 6H72Q78 6 78 12V85Q78 91 72 91H24Q18 91 18 85V12Q18 6 24 6Z" fill="{B}" {S}/>
<path d="M26 7V90" stroke="{V}" stroke-width="1.6"/>
<text x="52.5" y="23" text-anchor="middle" font-family="Bebas Neue" font-size="11.5" letter-spacing=".5" fill="{K}">PASAPORTE</text>
<g fill="none" stroke="{K}" stroke-width="2.3" stroke-linecap="round"><circle cx="52" cy="48" r="17"/><ellipse cx="52" cy="48" rx="7.5" ry="17"/><path d="M35 48H69M38 39H66M38 57H66"/></g>
<path d="M39 75H66M45 81H60" stroke="{K}" stroke-width="2.3" stroke-linecap="round"/></g>'''

camara = f'''<path d="M33 27L38 16Q39 14 42 14H58Q61 14 62 16L67 27Z" fill="{K}" {S}/><rect x="15" y="21" width="13" height="8" rx="2.5" fill="{R}" {S}/>
<rect x="6" y="27" width="88" height="57" rx="9" fill="{K}" {S}/><path d="M7.3 41H92.7V71H7.3Z" fill="{B}" {S}/>
<circle cx="50" cy="55" r="23" fill="{C}" {S}/><circle cx="50" cy="55" r="16.5" fill="{V}"/><circle cx="50" cy="55" r="11" fill="{AZ}"/><circle cx="50" cy="55" r="5.5" fill="{V}"/>
<circle cx="44" cy="49" r="3.4" fill="{W}"/><rect x="75" y="31.5" width="12" height="6" rx="2" fill="{C}" stroke="{V}" stroke-width="2"/>{luz("M44 19H56",.7)}'''

termo = f'''<path d="M66 41H79Q87 41 87 49V66Q87 74 79 74H66" fill="none" stroke="{V}" stroke-width="9"/>
<path d="M66 41H79Q87 41 87 49V66Q87 74 79 74H66" fill="none" stroke="{K}" stroke-width="3.8"/>
<path d="M40 5H60L63 21H37Z" fill="{V}" {S}/><path d="M60 8L73 11L62 15Z" fill="{K}" {S}/>
<path d="M36 21H64V27Q71 30 71 38V88Q71 95 64 95H36Q29 95 29 88V38Q29 30 36 27Z" fill="{O2}" {S}/>
<path d="M36 27H64" {S}/><path d="M29 82H71" {S}/><path d="M29 45H71V71H29Z" fill="{C}" {S}/>
<path d="M35 64Q41 65 45 61" fill="none" stroke="{B}" stroke-width="2.4" stroke-dasharray=".1 4.6" stroke-linecap="round"/>{avion(55,56,15,B,-30)}{luz("M36 40V37Q36 33 39 32")}'''

mate = f'''<path d="M57 40L77 7Q78.500 4.500 82 5L90 6" fill="none" stroke="{V}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M57 40L77 7Q78.500 4.500 82 5L90 6" fill="none" stroke="{K2}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M22 40C8 58 15 91 48 91S88 58 74 40Z" fill="{N}" {S}/>
<path d="M27 34C30 23 41 27 45 24S60 24 69 34Z" fill="{O2}" {S}/><path d="M36 31L39 29M47 30L50 28M58 31L60 30" stroke="{C}" stroke-width="2" stroke-linecap="round"/>
<rect x="17" y="33" width="62" height="11" rx="5" fill="{K}" {S}/>
<path d="M15.500 61Q48 72 80.500 61" fill="none" stroke="{V}" stroke-width="2.6"/><path d="M17 69Q48 80 79 69" fill="none" stroke="{V}" stroke-width="2.6"/>
{luz("M23 56Q24 51 27 48")}'''

mapa = f'''<path d="M7 27L35 17L65 27L93 17V81L65 91L35 81L7 91Z" fill="{C}" {S}/>
<path d="M35 17L65 27V91L35 81Z" fill="{K2}"/><path d="M8 58Q22 48 34 60T64 74V90L35 80L8 90Z" fill="{AZ}" fill-opacity=".75"/>
<path d="M66 40Q78 30 92 38V20L66 28Z" fill="{O2}" fill-opacity=".75"/>
<path d="M7 27L35 17L65 27L93 17V81L65 91L35 81L7 91ZM35 17V81M65 27V91" fill="none" {S}/>
<path d="M17 76Q28 62 40 66T64 56" fill="none" stroke="{B}" stroke-width="3.2" stroke-dasharray=".1 6.2" stroke-linecap="round"/>
<path d="M71 61C60 47 55 41 55 32A16 16 0 0 1 87 32C87 41 82 47 71 61Z" fill="{R}" {S}/><circle cx="71" cy="32" r="6" fill="{C}" {S}/>'''

brujula = f'''<circle cx="50" cy="10" r="6" fill="none" stroke="{V}" stroke-width="7.600"/><circle cx="50" cy="10" r="6" fill="none" stroke="{K}" stroke-width="2.6"/>
<circle cx="50" cy="56" r="38.500" fill="{N}" {S}/><circle cx="50" cy="56" r="29.500" fill="{C}" {S}/>
<path d="M50 30.500V35M50 77V81.500M24.500 56H29M71 56H75.500" {S}/>
<g transform="rotate(35 50 56)"><path d="M50 33L57 56H43Z" fill="{R}" {S}/><path d="M50 79L57 56H43Z" fill="{K}" {S}/></g><circle cx="50" cy="56" r="3.200" fill="{V}"/>
{luz("M17.500 48Q21 35 32 27.500")}'''

globo = f'''<path d="M66 8A42 42 0 0 1 28 79" fill="none" stroke="{V}" stroke-width="8" stroke-linecap="round"/><path d="M66 8A42 42 0 0 1 28 79" fill="none" stroke="{K}" stroke-width="3" stroke-linecap="round"/>
<path d="M50 80V88" stroke="{V}" stroke-width="8"/><path d="M28 95Q29 87 40 87H61Q72 87 73 95Z" fill="{N}" {S}/>
<clipPath id="gl"><circle cx="46" cy="42" r="32"/></clipPath><circle cx="46" cy="42" r="32" fill="{AZ}"/>
<g clip-path="url(#gl)" fill="{O2}" stroke="{V}" stroke-width="2" stroke-linejoin="round"><path d="M12 22Q24 6 40 10Q46 15 39 20Q42 26 34 28Q31 34 25 31Q17 33 12 22Z"/><path d="M31 37Q41 33 47 41Q55 45 49 53Q45 58 43 66Q39 74 36 66Q36 57 31 51Q27 43 31 37Z"/><path d="M58 21Q68 14 80 22V58Q70 60 66 50Q56 48 58 38Q63 32 58 21Z"/></g>
<circle cx="46" cy="42" r="32" fill="none" {S}/>{luz("M20 36Q23 24 32 18.500",.6)}'''

pasaje = f'''<g transform="rotate(-10 50 50)"><path d="M6 26H94V41A8 8 0 0 0 94 57V74H6V57A8 8 0 0 0 6 41Z" fill="{C}" {S}/>
<path d="M6 26H94V38H6Z" fill="{B}" {S}/><path d="M69 41V72" stroke="{V}" stroke-width="2" stroke-dasharray="2.500 3.500" stroke-linecap="round"/>
<text x="11" y="35.500" font-family="Bebas Neue" font-size="9" letter-spacing=".8" fill="{C}">PASAJE</text>
<text x="16.5" y="55" font-family="Bebas Neue" font-size="12.5" fill="{V}">MZA</text>{avion(41,50.7,9,N)}<text x="47.5" y="55" font-family="Bebas Neue" font-size="12.5" fill="{V}">GRU</text>
<path d="M17 65H34M42 65H60" stroke="{K}" stroke-width="3" stroke-linecap="round"/>
<path d="M73.500 44V68M77 44V68M82 44V68" stroke="{V}" stroke-width="2"/></g>'''

carpa = f'''<path d="M50 16L46 9M50 16L54 9" {S}/><path d="M50 15L95 84H5Z" fill="{N}" {S}/>
<path d="M50 15L72 84H28Z" fill="{K}" {S}/><path d="M50 32L62 84H38Z" fill="{V}"/><path d="M50 32Q49 62 33 84H28L50 15Z" fill="{C}" {S}/><path d="M50 32Q51 62 67 84H72L50 15Z" fill="{C}" {S}/>
<path d="M3 85H97" stroke="{V}" stroke-width="4" stroke-linecap="round"/><path d="M12 84Q14 76 18 84M82 84Q85 75 89 84" fill="{O2}" {S}/>'''

anteojos = f'''<path d="M14 40L22 23Q24 19 29 20M86 40L78 23Q76 19 71 20" fill="none" stroke="{V}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M42 45Q50 38 58 45" fill="none" stroke="{V}" stroke-width="7"/>
<path d="M5 41Q24 35 44 41Q46 70 26 72Q6 72 5 41Z" fill="{B}" stroke="{V}" stroke-width="5" stroke-linejoin="round"/><path d="M95 41Q76 35 56 41Q54 70 74 72Q94 72 95 41Z" fill="{B}" stroke="{V}" stroke-width="5" stroke-linejoin="round"/>
<path d="M9 43Q24 39 40 43Q40 50 38 55Q22 47 10 53Z" fill="{N}"/><path d="M91 43Q76 39 60 43Q60 50 62 55Q78 47 90 53Z" fill="{N}"/>
{luz("M14 47L20 44.500",.8,3)}{luz("M65 47L71 44.500",.8,3)}'''

OBJETOS = dict(mochila=mochila, valija=valija, pasaporte=pasaporte, camara=camara, termo=termo, mate=mate,
               mapa=mapa, brujula=brujula, globo=globo, pasaje=pasaje, carpa=carpa, anteojos=anteojos)
