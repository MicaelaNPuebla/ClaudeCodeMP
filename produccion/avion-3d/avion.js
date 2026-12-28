// Avión de la marca en 3D, de frente, que viene hacia la cámara. window.cuadro(t) dibuja el instante t (0 a 1).
import * as THREE from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';

const CREMA = '#F4EADB', BORDO = '#6B1424', KRAFT = '#D4B896';
const ANCHO = 1080, ALTO = 1920;
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setSize(ANCHO, ALTO);
renderer.setClearColor(0, 0);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const escena = new THREE.Scene();
escena.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
escena.environmentIntensity = 0.4;
const camara = new THREE.PerspectiveCamera(42, ANCHO / ALTO, 0.02, 200);
const sol = new THREE.DirectionalLight('#fff4e2', 2.4);
sol.position.set(-4, 7, 8);
escena.add(sol, new THREE.HemisphereLight('#ffffff', '#b98a72', 0.9));

const pintura = (extra) => new THREE.MeshPhysicalMaterial({ roughness: 0.42, clearcoat: 0.35, clearcoatRoughness: 0.25, ...extra });
const crema = pintura({ color: CREMA }), bordo = pintura({ color: BORDO }), kraft = pintura({ color: KRAFT, metalness: 0.4 });

const TROMPA = 3.4;
// Radio y caída del eje según la distancia s a la punta.
const radio = (s) => (s >= TROMPA ? 1 : Math.pow(1 - Math.pow(1 - s / TROMPA, 2), 0.66));
const caida = (s) => (s >= TROMPA ? 0 : -0.3 * Math.pow(1 - s / TROMPA, 2));

function tubo(desde, hasta, pasos, material, r = radio, c = caida) {
  const pos = [], uv = [], idx = [], lados = 96;
  for (let i = 0; i <= pasos; i++) {
    const f = i / pasos, s = desde + (hasta - desde) * f * (desde === 0 ? f : 1);
    for (let j = 0; j <= lados; j++) {
      const a = (j / lados) * Math.PI * 2;                 // 0 y 1: abajo; 0,5: arriba
      pos.push(-Math.sin(a) * r(s), -Math.cos(a) * r(s) + c(s), -s);
      uv.push(j / lados, 1 - (s - desde) / (hasta - desde));
    }
  }
  for (let i = 0; i < pasos; i++) for (let j = 0; j < lados; j++) {
    const a = i * (lados + 1) + j, b = a + lados + 1;
    idx.push(a, a + 1, b, b, a + 1, b + 1);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  material.side = THREE.DoubleSide;
  return new THREE.Mesh(g, material);
}

// Textura: x es el ángulo (el centro es la parte de arriba) e y la distancia a la punta.
function textura(largo, dibujar) {
  const c = document.createElement('canvas');
  c.width = 4096; c.height = 2048;
  const x = c.getContext('2d');
  x.fillStyle = CREMA; x.fillRect(0, 0, c.width, c.height);
  const X = (a) => (0.5 + a / (2 * Math.PI)) * c.width, Y = (s) => (s / largo) * c.height;
  // Panza bordó con filete kraft.
  for (const [borde, color] of [[1.86, KRAFT], [1.98, BORDO]]) {
    x.fillStyle = color;
    x.fillRect(0, 0, X(-borde), c.height); x.fillRect(X(borde), 0, c.width, c.height);
  }
  dibujar(x, X, Y);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  return t;
}

const avion = new THREE.Group();
escena.add(avion);

const cabina = [];
avion.add(tubo(0, TROMPA, 90, pintura({ map: textura(TROMPA, (x, X, Y) => {
  // Parabrisas: seis paños, con marco kraft.
  for (const lado of [-1, 1]) {
    const pano = [[[0.04, 0.5], [0.42, 0.55], [0.4, 0.98], [0.04, 0.92]], [[0.52, 0.57], [0.92, 0.7], [0.82, 1.14], [0.49, 1.0]],
      [[1.02, 0.76], [1.3, 0.96], [1.14, 1.3], [0.91, 1.18]]];
    for (const p of pano) {
      x.beginPath();
      p.forEach(([a, s], i) => x[i ? 'lineTo' : 'moveTo'](X(lado * a), Y(s)));
      x.closePath();
      x.lineJoin = 'round';
      x.strokeStyle = KRAFT; x.lineWidth = 40; x.stroke();
      const g = x.createLinearGradient(0, Y(0.5), 0, Y(1.2));
      g.addColorStop(0, '#22303f'); g.addColorStop(1, '#0c1119');
      x.strokeStyle = g; x.lineWidth = 12; x.stroke();
      x.fillStyle = g; x.fill();
    }
  }
}) })));
avion.add(tubo(TROMPA, 17, 40, pintura({ map: textura(13.6, (x, X, Y) => {
  for (const a of [-1.28, 1.28]) for (let s = 1.2; s < 12.4; s += 0.42) {
    x.fillStyle = '#1b2632';
    x.beginPath(); x.ellipse(X(a), Y(s), 44, 17, 0, 0, 7); x.fill();
  }
}) })));
avion.add(tubo(17, 22, 30, bordo, (s) => 1 - 0.86 * Math.pow((s - 17) / 5, 1.6), (s) => 0.55 * Math.pow((s - 17) / 5, 1.6)));

function placa(puntos, grosor, material) {
  const f = new THREE.Shape(puntos.map(([a, b]) => new THREE.Vector2(a, b)));
  const g = new THREE.ExtrudeGeometry(f, { depth: grosor, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 4 });
  return new THREE.Mesh(g, material);
}
const helices = [];
for (const lado of [-1, 1]) {
  // Ala: la forma se dibuja en planta (x hacia afuera, y hacia la cola) y se acuesta.
  const ala = placa([[0.5, 6.6], [9.6, 11.6], [9.7, 12.5], [4, 10.9], [0.5, 10.9]], 0.16, crema);
  ala.rotation.x = -Math.PI / 2;
  const g = new THREE.Group();
  g.add(ala);
  const punta = placa([[9.55, 11.6], [9.95, 12.0], [10.0, 12.6], [9.6, 12.5]], 0.16, bordo);
  punta.rotation.x = -Math.PI / 2;
  g.add(punta);
  g.scale.x = lado;
  g.position.y = -0.5; g.rotation.z = lado * 0.1;
  avion.add(g);
  const timon = placa([[0.2, 18.6], [3.4, 20.6], [3.4, 21.4], [0.2, 21.2]], 0.1, bordo);
  timon.rotation.x = -Math.PI / 2;
  const h = new THREE.Group(); h.add(timon); h.scale.x = lado; h.position.y = 0.45;
  avion.add(h);

  // Turbina.
  const m = new THREE.Group();
  const perfil = [[0.5, 0], [0.58, 0.04], [0.66, 0.2], [0.7, 0.7], [0.64, 1.7], [0.46, 2.3]].map(([r, z]) => new THREE.Vector2(r, z));
  const carcasa = new THREE.Mesh(new THREE.LatheGeometry(new THREE.SplineCurve(perfil).getPoints(40), 64), bordo.clone());
  carcasa.material.side = THREE.DoubleSide; carcasa.rotation.x = -Math.PI / 2;
  const aro = new THREE.Mesh(new THREE.TorusGeometry(0.54, 0.055, 20, 72), kraft);
  const fondo = new THREE.Mesh(new THREE.CircleGeometry(0.52, 48), new THREE.MeshStandardMaterial({ color: '#15100f', roughness: 0.9 }));
  fondo.position.z = -0.35;
  const helice = new THREE.Group();
  for (let k = 0; k < 16; k++) {
    const p = new THREE.Mesh(new THREE.BoxGeometry(0.09, 0.4, 0.02), new THREE.MeshStandardMaterial({ color: '#8d8580', metalness: 0.7, roughness: 0.4 }));
    p.geometry.translate(0, 0.29, 0); p.rotation.set(0, 0, (k / 16) * Math.PI * 2); p.rotateY(0.6);
    helice.add(p);
  }
  const cono = new THREE.Mesh(new THREE.SphereGeometry(0.14, 24, 16), crema);
  helice.add(cono); helice.position.z = -0.25;
  m.add(carcasa, aro, fondo, helice);
  m.position.set(lado * 3.3, -1.02, -7.2);
  helices.push(helice);
  avion.add(m);
}
const cola = placa([[17.6, 0.8], [20.2, 4.1], [21.3, 4.1], [21.4, 0.9]], 0.12, bordo);
cola.rotation.y = Math.PI / 2; cola.position.x = -0.06;
avion.add(cola);

const suave = (x) => x * x * (3 - 2 * x);
window.cuadro = (t) => {
  // La distancia baja en proporción constante: así crece parejo y se acelera al final.
  const d = 130 * Math.pow(0.13 / 130, Math.pow(t, 1.12));
  const k = 1 - suave(Math.min(t / 0.85, 1));
  avion.position.set(0.9 * k * Math.sin(t * 5), 0, -d);
  avion.rotation.set(0.16 * k + 0.04, 0.10 * k * Math.sin(t * 6), 0.26 * k * Math.cos(t * 7));
  // Sobre el final, la punta queda justo en el centro del cuadro.
  avion.position.y = 0.3 + 0.35 * k;
  helices.forEach((h, i) => { h.rotation.z = (i ? 1 : -1) * t * 41; });
  renderer.render(escena, camara);
};
window.lista = true;
