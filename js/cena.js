// Cena do topo: pontos soltos que se organizam num gráfico de barras 3D.
// Uma InstancedMesh (uma chamada de desenho), sem sombras, pausa fora da tela.
import * as THREE from 'three';

const raiz = document.documentElement;
const canvas = document.querySelector('.cena');
const topo = document.querySelector('.topo');
const caixa = document.querySelector('.topo-visual');
const reduzir = matchMedia('(prefers-reduced-motion: reduce)').matches;
const pequeno = innerWidth < 720;

function semCena() { raiz.classList.add('sem-3d'); }

let renderer;
try {
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'low-power' });
} catch (erro) {
  semCena();
  throw erro;
}

let limitePixel = Math.min(devicePixelRatio || 1, pequeno ? 1.5 : 1.75);
renderer.setPixelRatio(limitePixel);
renderer.setClearColor(0x000000, 0);

const PAPEL = 0xECEEE9;
const scene = new THREE.Scene();
scene.fog = new THREE.Fog(PAPEL, 38, 70);

const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
const alvo = new THREE.Vector3(0, 1.4, 0);

scene.add(new THREE.HemisphereLight(0xffffff, 0xc9cec6, 2.2));
const sol = new THREE.DirectionalLight(0xffffff, 2.4);
sol.position.set(-6, 14, 9);
scene.add(sol);

// Grade de barras: colunas = tempo, linhas = categorias
const COLS = pequeno ? 16 : 24;
const LINHAS = pequeno ? 8 : 11;
const N = COLS * LINHAS;
const PASSO = 1.0;

const geo = new THREE.BoxGeometry(0.7, 1, 0.7);
geo.translate(0, 0.5, 0);
const mat = new THREE.MeshStandardMaterial({ roughness: 0.6, metalness: 0 });
const barras = new THREE.InstancedMesh(geo, mat, N);
barras.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
barras.frustumCulled = false; // as barras saem da nuvem e se movem; a cena é pequena
scene.add(barras);

// Chão quadriculado discreto, como papel de gráfico
const grade = new THREE.GridHelper(Math.max(COLS, LINHAS) * PASSO + 4, Math.max(COLS, LINHAS) + 4, 0xb7bdb3, 0xcfd4cb);
grade.position.y = -0.01;
grade.material.transparent = true;
grade.material.opacity = 0.7;
scene.add(grade);

// Alturas finais: tendência de alta + sazonalidade + um pico
let aleatorio = 7;
function sorteio() { aleatorio = (aleatorio * 16807) % 2147483647; return aleatorio / 2147483647; }

const dados = [];
let maior = 0, indiceMaior = 0;
for (let c = 0; c < COLS; c++) {
  for (let l = 0; l < LINHAS; l++) {
    const x = c / (COLS - 1), z = l / (LINHAS - 1);
    const tendencia = 0.5 + 2.4 * x;
    const sazonal = 1.1 * Math.sin(x * Math.PI * 3.2 + z * 1.7);
    const pico = 2.6 * Math.exp(-(((x - 0.78) ** 2) / 0.012 + ((z - 0.42) ** 2) / 0.05));
    const h = Math.max(0.25, tendencia + sazonal * (0.4 + 0.6 * z) + pico + sorteio() * 0.35);
    const i = dados.length;
    if (h > maior) { maior = h; indiceMaior = i; }
    dados.push({
      gx: (c - (COLS - 1) / 2) * PASSO,
      gz: (l - (LINHAS - 1) / 2) * PASSO,
      h,
      // ponto de partida: nuvem solta acima da grade
      sx: (sorteio() - 0.5) * COLS * 1.3,
      sy: 2 + sorteio() * 7,
      sz: (sorteio() - 0.5) * LINHAS * 2.2,
      rot: sorteio() * Math.PI * 2,
      atraso: x * 0.9 + sorteio() * 0.25,
      ergue: 0,
    });
  }
}

// Cores: grafite claro nas barras baixas, tinta nas altas, marca-texto na maior
const claro = new THREE.Color(0xc3c9cf), escuro = new THREE.Color(0x2a3445), destaque = new THREE.Color(0xf2c230);
const cor = new THREE.Color();
dados.forEach((d, i) => {
  if (i === indiceMaior) cor.copy(destaque);
  else cor.copy(claro).lerp(escuro, Math.min(1, d.h / (maior * 0.85)));
  barras.setColorAt(i, cor);
});
barras.instanceColor.needsUpdate = true;

// Ponteiro: posição no chão (y = 0) e leve paralaxe da câmera
const ponteiro = new THREE.Vector2(0, 0);
const ponteiroSuave = new THREE.Vector2(0, 0);
const raio = new THREE.Raycaster();
const chao = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0);
const noChao = new THREE.Vector3();
let temPonteiro = false;

if (!reduzir) {
  topo.addEventListener('pointermove', (e) => {
    const r = canvas.getBoundingClientRect();
    ponteiro.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    temPonteiro = true;
  }, { passive: true });
  topo.addEventListener('pointerleave', () => { temPonteiro = false; ponteiro.set(0, 0); });
}

// Tamanho: no computador a cena ocupa o topo todo e se desloca para a direita do texto
let largo = false, alturaTopo = 1;
function ajustar() {
  const w = caixa.clientWidth, h = caixa.clientHeight;
  if (!w || !h) return;
  largo = matchMedia('(min-width: 60rem)').matches; // mesmo ponto de quebra do CSS
  alturaTopo = topo.offsetHeight || 1;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  if (largo) camera.setViewOffset(w, h, -w * 0.26, -h * 0.02, w, h);
  else camera.clearViewOffset();
  camera.updateProjectionMatrix();
  if (reduzir) desenhar(99);
}
new ResizeObserver(ajustar).observe(caixa);

const m = new THREE.Matrix4();
const q = new THREE.Quaternion();
const eixoY = new THREE.Vector3(0, 1, 0);
const pos = new THREE.Vector3();
const esc = new THREE.Vector3();
const saida = (t) => 1 - Math.pow(1 - t, 4);

function desenhar(segundos) {
  // rolagem: a câmera sobe e gira um pouco enquanto o topo sai da tela
  const rolagem = Math.min(1, scrollY / alturaTopo);
  ponteiroSuave.lerp(ponteiro, 0.06);

  const angulo = -0.62 + ponteiroSuave.x * 0.12 + rolagem * 0.35;
  const distancia = largo ? 37 : 27;
  camera.position.set(
    Math.sin(angulo) * distancia,
    13 + ponteiroSuave.y * 1.2 + rolagem * 6,
    Math.cos(angulo) * distancia
  );
  camera.lookAt(alvo);

  if (temPonteiro && !reduzir) {
    raio.setFromCamera(ponteiroSuave, camera);
    if (!raio.ray.intersectPlane(chao, noChao)) noChao.set(999, 0, 999);
  } else noChao.set(999, 0, 999);

  for (let i = 0; i < N; i++) {
    const d = dados[i];
    const t = saida(Math.min(1, Math.max(0, (segundos - 0.2 - d.atraso) / 1.3)));
    const dx = d.gx - noChao.x, dz = d.gz - noChao.z;
    const alvoErgue = Math.exp(-(dx * dx + dz * dz) / 5) * 1.4;
    d.ergue += (alvoErgue - d.ergue) * 0.08;
    const respira = reduzir || pequeno ? 0 : Math.sin(segundos * 0.9 + d.gx * 0.35) * 0.05 * t;
    const altura = d.h * (1 + respira) + d.ergue * t;

    pos.set(d.sx + (d.gx - d.sx) * t, d.sy * (1 - t), d.sz + (d.gz - d.sz) * t);
    q.setFromAxisAngle(eixoY, d.rot * (1 - t));
    const lado = 0.22 + 0.78 * t;
    esc.set(lado, 0.22 + (altura - 0.22) * t, lado);
    m.compose(pos, q, esc);
    barras.setMatrixAt(i, m);
  }
  barras.instanceMatrix.needsUpdate = true;
  renderer.render(scene, camera);
}

// Laço: só roda com o topo visível; reduz a resolução se o aparelho sofrer
let inicio = null, visivel = true, rodando = false;
let quadros = 0, somaQuadros = 0, ultimo = 0;

function quadro(agora) {
  if (inicio === null) inicio = agora;
  if (ultimo) { somaQuadros += agora - ultimo; quadros++; }
  ultimo = agora;
  if (quadros === 90) {
    if (somaQuadros / quadros > 30 && limitePixel > 1) {
      limitePixel = 1;
      renderer.setPixelRatio(1);
      ajustar();
    }
    quadros = 0; somaQuadros = 0;
  }
  const segundos = (agora - inicio) / 1000;
  // no celular, depois de montado, só redesenha quando algo muda (toque ou rolagem)
  if (pequeno && segundos > 3.5 && !temPonteiro && scrollY === ultimaRolagem && ponteiroSuave.lengthSq() < 1e-4) return;
  ultimaRolagem = scrollY;
  desenhar(segundos);
}
let ultimaRolagem = -1;

function ligar() {
  if (rodando || reduzir || !visivel) return;
  rodando = true; ultimo = 0;
  renderer.setAnimationLoop(quadro);
}
function desligar() {
  rodando = false;
  renderer.setAnimationLoop(null);
}

new IntersectionObserver(([e]) => {
  visivel = e.isIntersecting;
  if (visivel) ligar(); else desligar();
}).observe(topo);

canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); desligar(); semCena(); });

ajustar();
if (reduzir) desenhar(99); // estado final, parado
else ligar();
// se a imagem de reserva já entrou (rede lenta), a cena assume quando chega
raiz.classList.remove('sem-3d');
raiz.classList.add('com-3d');
