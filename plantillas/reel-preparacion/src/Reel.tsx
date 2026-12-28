import React from 'react';
import {AbsoluteFill, Easing, Img, Sequence, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, random} from 'remotion';
import {Video} from '@remotion/media';
import T from './textos.json';
import {ARMADO, CIERRE, CRUCE, Clip, FOTO, FUNDE, GIRA, PARTES, PASE, PLACA5, PLACA_INI, PREP, REMOLINO, VACIA, duraGrupo, iArm, iCierre, iFoto, iPlaca5, iPrep, iRem, iVacia, MORDIDAS, MORDIDAS_INI} from './tiempos';

const BORDO = '#6B1424', VINO = '#3F0E14', CREMA = '#F4EADB', KRAFT = '#D4B896';
const espera = delayRender('tipografías');
Promise.all([['Titan One', 'titan-one-latin-400-normal'], ['Shrikhand', 'shrikhand-latin-400-normal'], ['DM Sans', 'dm-sans-latin-500-normal'], ['Bebas Neue', 'bebas-neue-latin-400-normal']].map(([n, f]) =>
  new FontFace(n, `url(${staticFile(`marca/${f}.woff2`)})`).load().then((x) => document.fonts.add(x)))).then(() => continueRender(espera));

const fijo = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const sale = Easing.out(Easing.cubic), rebota = Easing.out(Easing.back(1.7));
const va = (f: number, de: number[], a: number[], easing = sale) => interpolate(f, de, a, {...fijo, easing});
const lleno: React.CSSProperties = {width: 1080, height: 1920, objectFit: 'cover'};

// Marco donde se ve la cocina. El pancito se para sobre su borde de arriba.
const MARCO = {x: 48, y: 560, w: 984, h: 1200, r: 44};

// ---------- piezas chicas ----------
const Ruta: React.FC<{y: number; color?: string}> = ({y, color = KRAFT}) => {
  const f = useCurrentFrame(), p = va(f, [0, 55], [0.35, 1]);
  const x = 170 + 640 * p, yy = (1 - p) * (1 - p) * 110 + 2 * (1 - p) * p * -20 + p * p * 40;
  return <div style={{position: 'absolute', left: 0, top: y, width: 1080, height: 140}}>
    <svg width={1080} height={140} style={{position: 'absolute', overflow: 'visible'}}>
      <defs><clipPath id={`r${y}`}><rect x={0} y={-60} width={x - 6} height={260} /></clipPath></defs>
      <path clipPath={`url(#r${y})`} d="M170 110 Q 490 -20 810 40" fill="none" stroke={color} strokeWidth={7} strokeLinecap="round" strokeDasharray="1 22" />
    </svg>
    <Img src={staticFile('marca/avion.svg')} style={{position: 'absolute', left: x, top: yy - 28, width: 58, height: 58, rotate: `${-16 + 28 * p}deg`}} />
  </div>;
};
const Etiqueta: React.FC<{children: React.ReactNode; tam?: number; fondo?: string; color?: string; giro?: number; fuente?: string; d?: number; estilo?: React.CSSProperties}> =
  ({children, tam = 44, fondo = KRAFT, color = VINO, giro = -2, fuente = 'Bebas Neue', d = 0, estilo}) => {
    const f = useCurrentFrame() - d;
    return <div style={{display: 'inline-block', padding: `${tam * 0.16}px ${tam * 0.42}px ${tam * 0.1}px`, borderRadius: 12, backgroundColor: fondo, color, font: `400 ${tam}px/1.08 "${fuente}"`, letterSpacing: fuente === 'Bebas Neue' ? '0.06em' : 0, whiteSpace: 'nowrap',
      boxShadow: '0 8px 18px rgba(63,14,20,.35)', translate: `${va(f, [0, 11], [-900, 0], rebota)}px 0px`, rotate: `${va(f, [0, 14], [giro - 8, giro], rebota)}deg`, ...estilo}}>{children}</div>;
  };
const Bandera: React.FC<{id: string; w?: number}> = ({id, w = 70}) => {
  const f = useCurrentFrame(), n = 18, t = w / n, h = w * 2 / 3;
  return <div style={{position: 'relative', width: w, height: h, flex: 'none'}}>{Array.from({length: n}, (_, j) => {
    const a = f / 7 - j / 3;
    return <div key={j} style={{position: 'absolute', left: j * t, width: t + 0.6, height: h, backgroundImage: `url(${staticFile(`marca/${id}.svg`)})`, backgroundSize: `${w}px ${h}px`, backgroundPosition: `-${j * t}px 0`, translate: `0px ${Math.sin(a) * 4}px`, filter: `brightness(${1 + Math.cos(a) * 0.1})`}} />;
  })}</div>;
};
const Sello: React.FC<{tipo: string; nombre: string}> = ({tipo, nombre}) => {
  const f = useCurrentFrame();
  return <div style={{position: 'absolute', left: 84, top: 1200, width: 290, height: 290, borderRadius: '50%', backgroundColor: 'rgba(244,234,219,.94)', border: `9px solid ${BORDO}`, boxSizing: 'border-box', display: 'grid', placeItems: 'center',
    rotate: '-13deg', scale: String(va(f, [0, 6], [2.6, 1], Easing.in(Easing.cubic))), opacity: va(f, [0, 4], [0, 1])}}>
    <div style={{position: 'absolute', inset: 9, borderRadius: '50%', border: `3px dashed ${BORDO}`}} />
    <div style={{textAlign: 'center', color: BORDO}}>
      <div style={{font: '400 29px/1 "Bebas Neue"', letterSpacing: '.06em'}}>{tipo.toUpperCase()}</div>
      <div style={{font: `400 ${nombre.length > 10 ? 37 : 36}px/1.05 "Titan One"`, margin: '10px 0'}}>{nombre.split(' ').map((l) => <div key={l}>{l}</div>)}</div>
      <div style={{font: '400 30px/1 "Bebas Neue"', letterSpacing: '.14em'}}>{tipo === 'Escala' ? 'LISTA' : 'LISTO'}</div>
    </div>
  </div>;
};

// ---------- personaje ----------
// Clips de 1080 x 460 (produccion/personaje-animado) pasados a WebP con transparencia, 30 por segundo.
// Entra desde el borde derecho, frena a los 2,95 s y actúa. Las suelas están 10 px arriba del borde de abajo.
const FRENA = 63; // cuadro en que el pancito ya está parado en la placa final
const CUADROS = {mira: 180, aprueba: 180, saluda: 180, sorpresa: 150, viajero: 180, 'bandera-ar': 195, 'bandera-ve': 195, 'bandera-us': 195, tres: 195};
const ALTOS: Partial<Record<keyof typeof CUADROS, number>> = {viajero: 560, 'bandera-ar': 560, 'bandera-ve': 560, 'bandera-us': 560, tres: 560};
const Personaje: React.FC<{clip: keyof typeof CUADROS; desde?: number; vel?: number; escala?: number; pisoY?: number; asoma?: boolean; dura?: number; corre?: number; entra?: boolean; luego?: number}> =
  ({clip, desde = 0, vel = 1, escala = 0.72, pisoY = MARCO.y - 10, asoma, dura, corre = 0, entra, luego}) => {
    const f = useCurrentFrame(), n = Math.min(CUADROS[clip], 1 + Math.floor(desde * 30 + Math.min(f, luego ? FRENA : f) * vel + (luego ? Math.max(0, f - FRENA) * luego : 0))), h = (ALTOS[clip] ?? 460) * escala, aire = 70;
    const y = asoma ? va(f, [0, 10], [h, 0], Easing.out(Easing.back(1.3))) + (dura ? va(f, [dura - 5, dura], [0, h], Easing.in(Easing.quad)) : 0) : 0;
    return <div style={{position: 'absolute', right: 0, top: pisoY + 10 * escala - h - aire, width: 1080, height: h + aire - (asoma ? 10 * escala : 0), overflow: 'hidden'}}>
      <Img src={staticFile(`personaje/clips/${clip}/${String(n).padStart(4, '0')}.webp`)} style={{position: 'absolute', right: -corre - (entra ? va(f, [0, 9], [560, 0]) : 0), top: aire + y, width: 1080 * escala, height: h}} />
    </div>;
  };

// ---------- 0. placa ----------
const Placa = () => <PlacaMarca abre bajada={T.placa.bajada} accion={T.placa.accion} tam={42} />;

// ---------- marco con tomas ----------
const Toma: React.FC<{c: Clip; i: number; cruce: number; golpe?: boolean}> = ({c, i, cruce, golpe}) => {
  const f = useCurrentFrame(), [n, d, y] = c;
  const zoom = golpe ? va(f, [0, 7], [1.14, 1.02]) + f / d * 0.03 : (i % 2 ? interpolate(f, [0, d], [1.1, 1.0]) : interpolate(f, [0, d], [1.0, 1.1]));
  return <AbsoluteFill style={{opacity: cruce ? va(f, [0, cruce], [0, 1], Easing.linear) : 1}}>
    <Video muted src={staticFile(`tramos/${n}.mp4`)} style={{width: MARCO.w, height: MARCO.w * 16 / 9, position: 'absolute', left: 0, top: -(MARCO.w * 16 / 9 - MARCO.h) * y / 100, scale: String(zoom)}} />
  </AbsoluteFill>;
};
const Marco: React.FC<{borde: string; children: React.ReactNode}> = ({borde, children}) =>
  <div style={{position: 'absolute', left: MARCO.x - 10, top: MARCO.y - 10, width: MARCO.w + 20, height: MARCO.h + 20, borderRadius: MARCO.r + 10, backgroundColor: borde, boxShadow: '0 22px 50px rgba(20,4,8,.45)'}}>
    <div style={{position: 'absolute', left: 10, top: 10, width: MARCO.w, height: MARCO.h, borderRadius: MARCO.r, overflow: 'hidden'}}>{children}</div>
  </div>;

// ---------- 1 a 3. ingredientes ----------
const Ingredientes: React.FC<{g: number}> = ({g}) => {
  const f = useCurrentFrame(), t = T.ingredientes[g], dura = duraGrupo[g];
  const x = va(f, [0, PASE], [1080, 0]) + (g < 2 ? va(f, [dura - PASE, dura], [0, -1080], Easing.in(Easing.cubic)) : 0);
  let ini = 0;
  return <AbsoluteFill>
    <AbsoluteFill style={{translate: `${x}px 0px`}}>
      <Marco borde={CREMA}>{PREP[g].map((c, i) => { const de = ini; ini += c[1] - CRUCE; return <Sequence key={c[0]} name={c[0]} from={de} durationInFrames={c[1]}><Toma c={c} i={i} cruce={i ? CRUCE : 0} /></Sequence>; })}</Marco>
      <Sequence name="Sello" from={dura - 30} layout="none"><Sello tipo={t.sello} nombre={t.titulo} /></Sequence>
    </AbsoluteFill>
    <AbsoluteFill style={{opacity: g < 2 ? va(f, [dura - PASE, dura - 2], [1, 0]) : 1}}>
      <div style={{position: 'absolute', left: 60, top: 256}}>
        <Etiqueta tam={42} d={3}>{t.etiqueta.toUpperCase()}</Etiqueta>
        <div style={{font: `400 ${t.titulo.length > 10 ? 58 : 98}px/1.1 "Titan One"`, color: CREMA, whiteSpace: 'nowrap', marginTop: 14, translate: `${va(f, [7, 18], [-900, 0], rebota)}px 0px`}}>{t.titulo}</div>
        <div style={{font: '500 38px/1.18 "DM Sans"', color: KRAFT, width: 560, textWrap: 'balance', marginTop: 6, translate: `${va(f, [12, 24], [-900, 0])}px 0px`}}>{t.bajada}</div>
      </div>
      <Sequence name="Personaje" from={5} layout="none"><Personaje clip={(['bandera-ar', 'bandera-ve', 'bandera-us'] as const)[g]} desde={g ? 1 : 1.2} vel={g ? 1 : 1.15} entra /></Sequence>
    </AbsoluteFill>
  </AbsoluteFill>;
};

// ---------- 4. remolino ----------
const FICHAS = ['p01_tomate', 'p05_palta_abrir', 'p10_panceta_picada', 'p03_zanahoria', 'p04_pollo_desmenuzado', 'p08_pollo_barbacoa', 'p02_tomate_cortado', 'p07_palta_con_pollo'];
const CX = 540, CY = 1130;
// Avión 3D (produccion/avion-3d): 48 cuadros con transparencia. Nace en NACE y termina tapando la pantalla.
const NACE = {x: 537, y: 889};
const Avion = () => {
  const f = useCurrentFrame() - (GIRA - 6);
  if (f < 0) return null;
  return <Img src={staticFile(`personaje/clips/avion/${String(Math.min(48, f + 1)).padStart(4, '0')}.webp`)} style={{...lleno, position: 'absolute', transformOrigin: `${NACE.x}px ${NACE.y}px`, scale: String(va(f, [0, 7], [0.12, 1]))}} />;
};
const Remolino = () => {
  const f = useCurrentFrame(), q = interpolate(f, [6, GIRA + 3], [0, 1], {...fijo, easing: Easing.bezier(0.5, 0, 0.8, 0.7)});
  const r = va(f, [0, 16], [MARCO.r, 492]), alto = va(f, [2, 18], [MARCO.h, MARCO.w]);
  return <AbsoluteFill style={{backgroundColor: BORDO, overflow: 'hidden'}}>
    <AbsoluteFill style={{translate: `0px ${(NACE.y - CY) * va(f, [16, GIRA], [0, 1], Easing.inOut(Easing.quad))}px`}}>
    <div style={{position: 'absolute', left: MARCO.x, top: CY - alto / 2 + va(f, [0, 16], [30, 0]), width: MARCO.w, height: alto, borderRadius: r, overflow: 'hidden', boxShadow: `0 0 0 10px ${CREMA}`, scale: String(1 - 0.985 * q), rotate: `${q * 600}deg`, opacity: f > GIRA + 2 ? 0 : 1}}>
      <Img src={staticFile('quietos/p11.jpg')} style={{width: MARCO.w, height: MARCO.w * 16 / 9, position: 'absolute', top: -(MARCO.w * 16 / 9 - alto) * 0.7}} />
    </div>
    {FICHAS.map((n, i) => {
      const p = interpolate(f, [i * 0.7 - 2, GIRA - 3 + i * 0.7], [0, 1], {...fijo, easing: Easing.bezier(0.3, 0.25, 0.8, 0.8)});
      const a = (i / 8) * Math.PI * 2 + p * Math.PI * 2.5, R = 1350 * (1 - p);
      return <Img key={n} src={staticFile(`quietos/${n}.jpg`)} style={{position: 'absolute', left: CX - 300, top: CY - 300, width: 600, height: 600, borderRadius: '50%', border: `14px solid ${CREMA}`, boxSizing: 'border-box',
        translate: `${Math.cos(a) * R}px ${Math.sin(a) * R}px`, rotate: `${p * 430}deg`, scale: String(1 - 0.93 * Math.pow(p, 1.3)), opacity: p >= 1 ? 0 : 1}} />;
    })}
    </AbsoluteFill>
    <div style={{position: 'absolute', left: 0, right: 0, top: 290, textAlign: 'center', rotate: `${Math.sin(f / 2.2) * 0.9}deg`}}>
      {T.remolino.map((l, i) => <div key={l}><Etiqueta fuente="Shrikhand" tam={92} d={i * 3 - 2} fondo={i ? CREMA : KRAFT} color={BORDO} giro={i ? 1.5 : -3} estilo={{marginTop: i ? -8 : 0}}>{l}</Etiqueta></div>)}
    </div>
    <Avion />
  </AbsoluteFill>;
};

// ---------- 5 y 6. armado y decoración ----------
const Cartel: React.FC<{id: string; nombre: string[]; dura: number}> = ({id, nombre, dura}) => {
  const f = useCurrentFrame();
  return <div style={{position: 'absolute', left: 48, top: 366, height: 150, display: 'flex', alignItems: 'center', gap: 60, translate: `${va(f, [0, 13], [-800, 0], rebota) + va(f, [dura - 7, dura], [0, -800], Easing.in(Easing.cubic))}px 0px`}}>
    <Bandera id={id} />
    <div style={{font: '400 50px/1.05 "Titan One"', color: BORDO, textAlign: 'center', whiteSpace: 'nowrap'}}>{nombre.map((l) => <div key={l}>{l.toUpperCase()}</div>)}</div>
    <Bandera id={id} />
  </div>;
};
const Armado = () => {
  const f = useCurrentFrame();
  let ini = 0;
  return <AbsoluteFill style={{backgroundColor: CREMA}}>
    <AbsoluteFill style={{scale: String(va(f, [0, 24], [1.5, 1])), transformOrigin: `${CX}px ${CY}px`}}>
      <Marco borde={BORDO}>{ARMADO.map((c, i) => { const de = ini; ini += c[1]; return <Sequence key={c[0]} name={c[0]} from={de} durationInFrames={c[1]}><Toma c={c} i={i} cruce={0} golpe={i > 0} /></Sequence>; })}</Marco>
    </AbsoluteFill>
    {['ar', 've', 'us'].map((b, i) => { const d = PARTES[i + 1] - PARTES[i]; return <Sequence key={b} name={`Cartel ${b}`} from={PARTES[i]} durationInFrames={d} layout="none"><Cartel id={b} nombre={T.armado[i]} dura={d} /></Sequence>; })}
    <Sequence name="Último toque" from={PARTES[3]} layout="none">
      <div style={{position: 'absolute', left: 60, top: 340}}>{T.decoracion.map((l, i) => <div key={l}><Etiqueta fuente="Shrikhand" tam={i ? 48 : 68} d={i * 4} fondo={i ? KRAFT : BORDO} color={i ? VINO : CREMA} giro={i ? 1 : -2} estilo={{marginTop: i ? -4 : 0}}>{l}</Etiqueta></div>)}</div>
    </Sequence>
    <Sequence name="Personaje llega" from={PARTES[0] - 12} durationInFrames={PARTES[1] - PARTES[0] + 12} layout="none"><Personaje clip="tres" corre={95} /></Sequence>
    {(['aprueba', 'mira', 'aprueba'] as const).map((c, k) => { const d = PARTES[k + 2] - PARTES[k + 1]; return <Sequence key={k} name={`Personaje ${c}`} from={PARTES[k + 1]} durationInFrames={d} layout="none"><Personaje clip={c} desde={3.05} vel={0.66} asoma dura={k < 2 ? d : undefined} /></Sequence>; })}
  </AbsoluteFill>;
};

// ---------- 7 a 10 ----------
// Ruta que cruza la pantalla por detrás de la foto y termina en el ícono de ubicación.
const TRAMOS = [[[-60, 1610], [240, 1800], [640, 1770], [780, 1480]], [[920, 1190], [1100, 1130], [1046, 800]], [[1022, 680], [1030, 560], [932, 418]]];
const PUNTOS = (() => {
  const o: [number, number][] = []; let a = TRAMOS[0][0];
  TRAMOS.forEach((t, k) => { const [b, c, d] = k ? t : t.slice(1); for (let i = 0; i < 80; i++) { const u = i / 80, v = 1 - u; o.push([0, 1].map((n) => v ** 3 * a[n] + 3 * v * v * u * b[n] + 3 * v * u * u * c[n] + u ** 3 * d[n]) as [number, number]); } a = d; });
  return [...o, a as [number, number]];
})();
const LARGO = PUNTOS.reduce<number[]>((l, p, i) => [...l, i ? l[i - 1] + Math.hypot(p[0] - PUNTOS[i - 1][0], p[1] - PUNTOS[i - 1][1]) : 0], []);
const enRuta = (d: number) => { const i = Math.max(1, LARGO.findIndex((l) => l >= d)), u = (d - LARGO[i - 1]) / (LARGO[i] - LARGO[i - 1] || 1), [a, b] = [PUNTOS[i - 1], PUNTOS[i]]; return {x: a[0] + (b[0] - a[0]) * u, y: a[1] + (b[1] - a[1]) * u, g: Math.atan2(b[1] - a[1], b[0] - a[0]) * 180 / Math.PI}; };
const RutaDestino = () => {
  const f = useCurrentFrame(), fin = LARGO[LARGO.length - 1], d = interpolate(f, [4, 56], [60, fin - 62], {...fijo, easing: Easing.inOut(Easing.quad)}), a = enRuta(d);
  return <><svg width={1080} height={1920} style={{position: 'absolute'}}>{Array.from({length: Math.floor(fin / 30)}, (_, i) => i * 30).map((l) => { const p = enRuta(l + 0.01); return <circle key={l} cx={p.x} cy={p.y} r={6} fill={KRAFT} opacity={l < d - 40 ? 1 : 0.38} />; })}</svg>
    <Img src={staticFile('marca/avion.svg')} style={{position: 'absolute', left: a.x - 42, top: a.y - 42, width: 84, height: 84, rotate: `${a.g}deg`}} /></>;
};
const Ubicacion = () => {
  const f = useCurrentFrame() - 12, cae = interpolate(f, [0, 20], [-420, 0], {...fijo, easing: Easing.bounce}), late = f > 44 ? 1 + Math.sin(Math.min(1, (f - 44) / 9) * Math.PI) * 0.16 : 1;
  return <svg width={92} height={122} viewBox="0 0 92 122" style={{position: 'absolute', left: 886, top: 282, translate: `0px ${cae}px`, scale: String(late), transformOrigin: '50% 100%'}}>
    <path d="M46 119 C 40 96 6 76 6 45 A 40 40 0 0 1 86 45 C 86 76 52 96 46 119 Z" fill={CREMA} stroke={VINO} strokeWidth={4} /><circle cx={46} cy={45} r={17} fill={BORDO} /></svg>;
};
const Polaroid = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{backgroundColor: BORDO, opacity: va(f, [0, FUNDE], [0, 1])}}>
    <RutaDestino />
    <div style={{position: 'absolute', left: 84, top: 270}}><Etiqueta fuente="Shrikhand" tam={88} d={8} giro={-2} fondo={KRAFT} color={BORDO}>{T.foto_clienta.titulo}</Etiqueta><br /><Etiqueta fuente="Shrikhand" tam={48} d={13} giro={1} fondo={CREMA} color={BORDO} estilo={{marginTop: -4}}>{T.foto_clienta.pie}</Etiqueta></div>
    <Ubicacion />
    <div style={{position: 'absolute', left: 90, top: 530, width: 900, height: 1040, backgroundColor: CREMA, borderRadius: 18, boxShadow: '0 30px 70px rgba(20,4,8,.55)', rotate: `${va(f, [2, 18], [9, -2.5], rebota)}deg`, scale: String(va(f, [2, 18], [1.35, 1]))}}>
      <div style={{position: 'absolute', left: 36, top: 36, width: 828, height: 860, overflow: 'hidden', borderRadius: 8}}>
        <Img src={staticFile('fotos/entera.jpg')} style={{position: 'absolute', width: 828, top: -330, left: 0, scale: String(interpolate(f, [0, FOTO], [1, 1.07]))}} />
      </div>
      <div style={{position: 'absolute', left: 0, right: 0, top: 926, textAlign: 'center', font: '400 52px/1.2 "Bebas Neue"', letterSpacing: '.1em', color: BORDO}}>ARGENTINA · VENEZUELA · ESTADOS UNIDOS</div>
    </div>
  </AbsoluteFill>;
};
const Vacia = () => {
  const f = useCurrentFrame(), z = va(f, [22, VACIA - 14], [0, 1], Easing.inOut(Easing.cubic));
  return <AbsoluteFill>
    <Img src={staticFile('fotos/vacia.jpg')} style={{...lleno, transformOrigin: '817px 645px', scale: String(1 + z * 0.6), translate: `${-150 * z}px ${200 * z}px`}} />
    <div style={{position: 'absolute', left: 60, top: 270}}><Etiqueta fuente="Shrikhand" tam={118} d={6} fondo={CREMA} color={BORDO} giro={-2.5}>{T.bandeja_vacia[0]}</Etiqueta><br /><Etiqueta fuente="Shrikhand" tam={50} d={12} fondo={BORDO} color={CREMA} giro={1} estilo={{marginTop: 2}}>{T.bandeja_vacia[1]}</Etiqueta></div>
    <div style={{position: 'absolute', left: 0, top: 1500, width: 1080, height: 420, backgroundColor: BORDO, borderTop: `10px solid ${CREMA}`, boxSizing: 'border-box', translate: `0px ${va(f, [0, 10], [430, 0])}px`}} />
    <Sequence name="Personaje sorpresa" from={12} layout="none"><Personaje clip="sorpresa" desde={3.05} vel={0.75} escala={0.86} pisoY={1500} asoma /></Sequence>
  </AbsoluteFill>;
};
// Las 3 mordidas de la A en la placa final. a-entera.png sale de logos/logo-poroso.svg sin la máscara;
// los círculos son los de esa máscara, en píxeles de logo-centrado.png (4x, corrido -236,-186).
// Al terminar se desmonta y queda logo-centrado.png tal cual.
const BOCADOS = [[620.4, 182.2, 22.3], [651, 202, 36], [652.8, 236.2, 22.3]].map(([x, y, r]) => [x * 4 - 236, (y - 55) * 4 - 186, r * 4]);
const A = {x: 1815, y: 300, w: 745, h: 710};
const Mordidas: React.FC<{ancho: number; cuando: number[]}> = ({ancho, cuando}) => {
  const f = useCurrentFrame(), z = ancho / 2610, fin = cuando[2] + 10;
  const ult = cuando.filter((m) => f >= m).length - 1, q = ult < 0 ? 99 : f - cuando[ult];
  const golpe = q < 10 ? Math.exp(-q / 2.6) * Math.cos(q * 1.1) * (1 - q / 10) : 0;
  return <>
    {f < fin ? <div style={{position: 'absolute', left: A.x * z, top: A.y * z, width: A.w * z, height: A.h * z, backgroundColor: BORDO}}>
      <svg width={A.w * z} height={A.h * z} viewBox={`${A.x} ${A.y} ${A.w} ${A.h}`} style={{display: 'block', overflow: 'visible', transformOrigin: '50% 100%', translate: `${-5 * golpe}px ${3 * golpe}px`, rotate: `${-1.6 * golpe}deg`}}>
        <mask id="bocados" maskUnits="userSpaceOnUse" x={A.x} y={A.y} width={A.w} height={A.h}>
          <rect x={A.x} y={A.y} width={A.w} height={A.h} fill="#fff" />
          {BOCADOS.map(([x, y, r], i) => { const p = [0, 0.55, 0.85, 1][Math.max(0, Math.min(3, f - cuando[i] + 1))]; return p ? <circle key={i} cx={x + (1 - p) * r} cy={y - (1 - p) * r * 0.4} r={r * p} fill="#000" /> : null; })}
        </mask>
        <image href={staticFile('marca/a-entera.png')} x={A.x} y={A.y} width={A.w} height={A.h} mask="url(#bocados)" />
      </svg>
    </div> : null}
    {cuando.map((m, i) => f < m || f > m + 20 ? null : Array.from({length: 7}, (_, k) => {
      const u = f - m, al = (n: number) => random(`miga-${i}-${k}-${n}`), [x, y, r] = BOCADOS[i];
      const tam = 7 + al(1) * 9, vx = -1.5 + al(2) * 6, vy = -5.5 + al(3) * 4;
      return <div key={`${i}-${k}`} style={{position: 'absolute', left: (x + (al(4) - 0.5) * r) * z + vx * u, top: (y + (al(5) - 0.3) * r) * z + vy * u + 0.42 * u * u, width: tam, height: tam * 0.78, borderRadius: '46% 54% 60% 40%', backgroundColor: k % 3 ? '#F1E6D2' : '#D9C29A', rotate: `${al(6) * 180 + u * 9}deg`, opacity: va(u, [11, 20], [1, 0])}} />;
    }))}
  </>;
};
// La misma placa abre y cierra el reel. "abre": logo y textos ya visibles en el primer cuadro.
const PlacaMarca: React.FC<{abre?: boolean; bajada: string; accion: string; tam?: number}> = ({abre, bajada, accion, tam = 54}) => {
  const f = useCurrentFrame(), M = 740;
  const sube = (d: number) => abre ? {} : ({opacity: va(f, [d, d + 8], [0, 1]), translate: `0px ${va(f, [d, d + 12], [44, 0])}px`});
  return <AbsoluteFill style={{backgroundColor: BORDO, opacity: abre ? 1 : va(f, [0, FUNDE], [0, 1])}}>
    <Ruta y={258} />
    <div style={{position: 'absolute', left: 170, top: 410, width: M, ...sube(2)}}>
      <Img src={staticFile('marca/logo-centrado.png')} style={{display: 'block', width: '100%'}} />
      <Mordidas ancho={M} cuando={abre ? MORDIDAS_INI : MORDIDAS} />
      <div style={{position: 'absolute', left: 0, right: 0, top: M * 0.4256, textAlign: 'center', whiteSpace: 'nowrap', font: `400 ${M * 0.04884}px/1.25 Shrikhand`, color: CREMA}}>Un viaje de sabores en cada porción</div>
    </div>
    <div style={{position: 'absolute', left: 170, top: 1282, height: 5, borderRadius: 3, backgroundColor: KRAFT, width: va(f, [4, 26], [0, 740])}} />
    <Sequence name="Personaje saluda" from={4} layout="none"><Personaje clip={abre ? 'viajero' : 'saluda'} desde={0.2} vel={1.3} escala={1.18} pisoY={1282} luego={abre ? undefined : 0.9} /></Sequence>
    <div style={{position: 'absolute', left: 100, right: 100, top: 1304, textAlign: 'center', font: '400 54px/1.15 "Bebas Neue"', letterSpacing: '.07em', color: KRAFT, whiteSpace: 'nowrap', ...sube(16)}}>{bajada.toUpperCase()}</div>
    <div style={{position: 'absolute', left: 0, right: 0, top: 1388, textAlign: 'center'}}><div style={{display: 'inline-block', padding: '26px 48px', borderRadius: 60, backgroundColor: CREMA, color: BORDO, font: `400 ${tam}px/${abre ? '60px' : 1.1} "Titan One"`, whiteSpace: 'nowrap', scale: String((abre ? 1 : va(f, [22, 34], [0, 1], rebota)) * (1 + Math.max(0, Math.sin((f - 40) / 6)) * 0.03))}}>{abre ? accion : <span style={{position: 'relative', display: 'inline-block'}}><span style={{visibility: 'hidden'}}>Pedí la tuya por mensaje</span><span style={{position: 'absolute', left: -60, right: -60, top: 0, fontSize: 41, lineHeight: '59px'}}>{accion}</span></span>}</div></div>
  </AbsoluteFill>;
};
const Cierre = () => <PlacaMarca bajada={T.cierre.bajada} accion={T.cierre.accion} />;

export const Reel = () => <AbsoluteFill style={{backgroundColor: BORDO}}>
  <Sequence name="0. Placa" durationInFrames={PLACA_INI}><Placa /></Sequence>
  <Sequence name="Fondo ingredientes" from={PLACA_INI - 1} durationInFrames={iRem - PLACA_INI + 1}><AbsoluteFill style={{backgroundColor: BORDO}} /></Sequence>
  {PREP.map((_, g) => <Sequence key={g} name={`${g + 1}. Ingredientes ${T.ingredientes[g].titulo}`} from={iPrep[g]} durationInFrames={duraGrupo[g]}><Ingredientes g={g} /></Sequence>)}
  <Sequence name="4. Remolino" from={iRem} durationInFrames={REMOLINO}><Remolino /></Sequence>
  <Sequence name="5 y 6. Armado y decoración" from={iArm} durationInFrames={PARTES[4]}><Armado /></Sequence>
  <Sequence name="7. Foto de la clienta" from={iFoto} durationInFrames={FOTO}><Polaroid /></Sequence>
  <Sequence name="8. Placa 5 minutos (Hyperframes)" from={iPlaca5} durationInFrames={PLACA5}><Video muted src={staticFile('placa.mp4')} style={lleno} /></Sequence>
  <Sequence name="9. Bandeja vacía" from={iVacia} durationInFrames={VACIA}><Vacia /></Sequence>
  <Sequence name="10. Cierre" from={iCierre} durationInFrames={CIERRE}><Cierre /></Sequence>
</AbsoluteFill>;
