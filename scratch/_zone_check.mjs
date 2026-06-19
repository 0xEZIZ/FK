
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

// ════════════════════════════════════════════════════════════════════
//  ДАННЫЕ ЗОН ПОРАЖЕНИЯ FK-2000 (из «Альбома параметров зоны поражения»)
//  Модель: {R_near (R_JY), R_far (R_YY), eps_max (°), H_max} — км.
//  Вертикальное сечение зоны = область { R_near ≤ R ≤ R_far,
//      угол места ≤ eps_max, высота ≤ H_max }. 3D = тело вращения.
// ════════════════════════════════════════════════════════════════════
const ZONES = [
    { group: 'Ракеты / авиасредства',
      items: [
        { id:'cruise',    name:'Крылатая ракета',            rcs:'0.1 м²', vm:'300 м/с', rNear:1.2, rFar:11, eMax:65, hMax:9 },
        { id:'bomb',      name:'Авиабомба точн. наведения',  rcs:'0.1 м²', vm:'300 м/с', rNear:1.0, rFar:10, eMax:65, hMax:8 },
        { id:'ag300',     name:'Ракета «Воздух-земля»',      rcs:'0.1 м²', vm:'300 м/с', rNear:1.0, rFar:10, eMax:65, hMax:8 },
        { id:'ag600',     name:'Ракета «Воздух-земля»',      rcs:'0.1 м²', vm:'600 м/с', rNear:4.0, rFar:10, eMax:55, hMax:8 },
      ]},
    { group: 'Самолёты / вертолёты',
      items: [
        { id:'heli',      name:'Боевой вертолёт',            rcs:'5 м²',   vm:'110 м/с', rNear:3.0, rFar:22, eMax:65, hMax:12 },
        { id:'plane300',  name:'Самолёт (неподв. крыло)',    rcs:'2 м²',   vm:'300 м/с', rNear:3.0, rFar:22, eMax:65, hMax:12 },
        { id:'plane600',  name:'Самолёт (неподв. крыло)',    rcs:'2 м²',   vm:'600 м/с', rNear:4.0, rFar:15, eMax:55, hMax:8 },
      ]},
    { group: 'БПЛА (дроны)',
      items: [
        { id:'uavBig',    name:'Большой БПЛА',               rcs:'0.1 м²', vm:'100 м/с', rNear:1.5, rFar:12, eMax:65, hMax:10 },
        { id:'uavSmall',  name:'Маленький БПЛА',             rcs:'0.01 м²',vm:'50 м/с',  rNear:1.0, rFar:5,  eMax:65, hMax:4 },
      ]},
    { group: 'Зона поражения пушкой',
      items: [
        { id:'gun1', name:'Пушка · Vm > 350 м/с',         rcs:'—', vm:'>350 м/с',    rNear:0.2, rFar:2.0, eMax:82, hMax:2.0 },
        { id:'gun2', name:'Пушка · 100 < Vm ≤ 350 м/с',   rcs:'—', vm:'100–350 м/с', rNear:0.2, rFar:1.5, eMax:82, hMax:1.5 },
        { id:'gun3', name:'Пушка · 50 < Vm ≤ 100 м/с',    rcs:'—', vm:'50–100 м/с',  rNear:0.2, rFar:1.3, eMax:82, hMax:1.3 },
        { id:'gun4', name:'Пушка · 10 < Vm ≤ 50 м/с',     rcs:'—', vm:'10–50 м/с',   rNear:0.2, rFar:1.1, eMax:82, hMax:1.1 },
        { id:'gun5', name:'Пушка · Vm ≤ 10 м/с (назем.)', rcs:'—', vm:'≤10 м/с',     rNear:0.2, rFar:1.6, eMax:82, hMax:1.6 },
      ]},
];
const ALL = ZONES.flatMap(g => g.items);
const DEFAULTS = Object.fromEntries(ALL.map(z => [z.id, {rNear:z.rNear, rFar:z.rFar, eMax:z.eMax, hMax:z.hMax}]));

// Текущее состояние (живые параметры — их меняют слайдеры)
let cur = { id:'cruise', rNear:1.2, rFar:11, eMax:65, hMax:9 };
let view2d = 'side';   // 'side' | 'top'

const deg = d => d * Math.PI / 180;

// Профиль зоны: для высоты h → [внутр. радиус rI, внешн. радиус rO]
function radiiAtHeight(h, p) {
    const eMaxR = deg(p.eMax);
    const Htop = Math.min(p.hMax, p.rFar * Math.sin(eMaxR));
    if (h < 0 || h > Htop + 1e-6) return null;
    const rO = Math.sqrt(Math.max(p.rFar*p.rFar - h*h, 0));
    const innerArc = Math.sqrt(Math.max(p.rNear*p.rNear - h*h, 0));
    const innerAngle = h / Math.tan(eMaxR);
    let rI = Math.max(innerArc, innerAngle);
    if (rI > rO) rI = rO;
    return { rI, rO, Htop };
}
function zoneTop(p) {
    return Math.min(p.hMax, p.rFar * Math.sin(deg(p.eMax)));
}
// Точка внутри зоны? (slant R, угол места el в градусах)
function isInside(R, elDeg, p) {
    const h = R * Math.sin(deg(elDeg));
    return (R >= p.rNear && R <= p.rFar && elDeg <= p.eMax + 1e-6 && h <= p.hMax + 1e-6);
}

// ════════════════════════════════════════════════════════════════════
//  3D СЦЕНА
// ════════════════════════════════════════════════════════════════════
const container = document.getElementById('canvas-container');
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x070b14);

const camera = new THREE.PerspectiveCamera(45, container.clientWidth / container.clientHeight, 0.1, 600);
camera.position.set(26, 20, 32);

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
renderer.setSize(container.clientWidth, container.clientHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
container.appendChild(renderer.domElement);

const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0, 3, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 3;
controls.maxDistance = 160;
controls.update();

scene.add(new THREE.AmbientLight(0x334466, 0.7));
const dir = new THREE.DirectionalLight(0xffeedd, 1.4); dir.position.set(14, 30, 14); scene.add(dir);
const dir2 = new THREE.DirectionalLight(0x4488ff, 0.5); dir2.position.set(-10, 6, -12); scene.add(dir2);

const grid = new THREE.GridHelper(50, 25, 0x2a4a7a, 0x16243f);
grid.position.y = -0.01; scene.add(grid);

// ── Радарная станция ──
const radarGroup = new THREE.Group(); scene.add(radarGroup);
radarGroup.add(new THREE.Mesh(
    new THREE.CylinderGeometry(0.6, 0.85, 0.25, 32),
    new THREE.MeshStandardMaterial({ color: 0x3a5a8a, metalness: 0.7, roughness: 0.3 })));
radarGroup.children[0].position.y = 0.12;
const tower = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 1.3, 12),
    new THREE.MeshStandardMaterial({ color: 0x5a7aaa, metalness: 0.5, roughness: 0.4 }));
tower.position.y = 0.85; radarGroup.add(tower);
const dish = new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 12),
    new THREE.MeshStandardMaterial({ color: 0x8ab0ff, metalness: 0.6, roughness: 0.2, emissive: 0x1a3a6a, emissiveIntensity: 0.3 }));
dish.position.y = 1.6; radarGroup.add(dish);
const ring = new THREE.Mesh(new THREE.TorusGeometry(0.38, 0.03, 8, 24),
    new THREE.MeshStandardMaterial({ color: 0x6a9aee, emissive: 0x2a5aaa, emissiveIntensity: 0.5 }));
ring.position.y = 1.6; ring.rotation.x = Math.PI / 2; radarGroup.add(ring);

// ── Зона (тело вращения) ──
let zoneGroup = new THREE.Group(); scene.add(zoneGroup);

function disposeGroup(g) {
    while (g.children.length) {
        const c = g.children[0];
        if (c.geometry) c.geometry.dispose();
        if (c.material) c.material.dispose();
        g.remove(c);
    }
}

function buildZone3D(p) {
    disposeGroup(zoneGroup);
    const Htop = zoneTop(p);
    if (Htop <= 0.01 || p.rFar <= p.rNear) return;

    const N = 40;
    const outer = [], inner = [];
    for (let i = 0; i <= N; i++) {
        const h = (i / N) * Htop;
        const r = radiiAtHeight(h, p);
        if (!r) continue;
        outer.push(new THREE.Vector2(Math.max(r.rO, 0.001), h));
        inner.push(new THREE.Vector2(Math.max(r.rI, 0.001), h));
    }
    if (outer.length < 2) return;

    const fillMat = new THREE.MeshPhysicalMaterial({
        color: 0x39d98a, transparent: true, opacity: 0.18, side: THREE.DoubleSide,
        roughness: 0.35, metalness: 0.0, depthWrite: false, emissive: 0x0c5a34, emissiveIntensity: 0.25
    });
    const SEG = 72;
    // Внешняя и внутренняя стенки (вращение профиля вокруг оси Y)
    const outerGeo = new THREE.LatheGeometry(outer, SEG);
    const innerGeo = new THREE.LatheGeometry(inner, SEG);
    zoneGroup.add(new THREE.Mesh(outerGeo, fillMat));
    zoneGroup.add(new THREE.Mesh(innerGeo, fillMat));

    // Нижнее кольцо (на земле) и верхнее кольцо
    const r0 = radiiAtHeight(0, p), rT = radiiAtHeight(Htop, p);
    function annulus(rIn, rOut, y) {
        if (rOut - rIn < 0.01) return;
        const g = new THREE.RingGeometry(Math.max(rIn,0.001), rOut, SEG);
        const m = new THREE.Mesh(g, fillMat);
        m.rotation.x = -Math.PI / 2; m.position.y = y;
        zoneGroup.add(m);
    }
    if (r0) annulus(r0.rI, r0.rO, 0);
    if (rT && rT.rO - rT.rI > 0.05) annulus(rT.rI, rT.rO, Htop);

    // Контурные кольца на нескольких высотах (для читаемости)
    const lineMat = new THREE.LineBasicMaterial({ color: 0x6fe6aa, transparent: true, opacity: 0.55 });
    const inMat   = new THREE.LineBasicMaterial({ color: 0xffc24d, transparent: true, opacity: 0.45 });
    function circle(rad, y, mat) {
        if (rad < 0.02) return;
        const pts = [];
        for (let i = 0; i <= SEG; i++) {
            const a = (i / SEG) * Math.PI * 2;
            pts.push(new THREE.Vector3(rad * Math.cos(a), y, rad * Math.sin(a)));
        }
        zoneGroup.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), mat));
    }
    for (let i = 0; i <= 6; i++) {
        const h = (i / 6) * Htop;
        const r = radiiAtHeight(h, p);
        if (!r) continue;
        circle(r.rO, h, lineMat);
        circle(r.rI, h, inMat);
    }
    // Меридианные рёбра
    for (let k = 0; k < 24; k++) {
        const a = (k / 24) * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a);
        const po = [], pi = [];
        for (const v of outer) po.push(new THREE.Vector3(v.x*ca, v.y, v.x*sa));
        for (const v of inner) pi.push(new THREE.Vector3(v.x*ca, v.y, v.x*sa));
        zoneGroup.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(po),
            new THREE.LineBasicMaterial({ color: 0x39d98a, transparent: true, opacity: 0.12 })));
        zoneGroup.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(pi),
            new THREE.LineBasicMaterial({ color: 0xf0a030, transparent: true, opacity: 0.12 })));
    }
}

// ── Цель ──
const targetGroup = new THREE.Group(); scene.add(targetGroup);
const targetMesh = new THREE.Mesh(new THREE.SphereGeometry(0.32, 16, 16),
    new THREE.MeshStandardMaterial({ color: 0xff4466, emissive: 0xff2244, emissiveIntensity: 0.5, metalness: 0.3, roughness: 0.4 }));
targetGroup.add(targetMesh);
targetGroup.add(new THREE.PointLight(0xff4466, 0.4, 5));
const trailMat = new THREE.LineBasicMaterial({ color: 0xff4466, transparent: true, opacity: 0.3, depthWrite: false });
const trailGeo = new THREE.BufferGeometry();
trailGeo.setAttribute('position', new THREE.BufferAttribute(new Float32Array(6), 3));
targetGroup.add(new THREE.Line(trailGeo, trailMat));

// ════════════════════════════════════════════════════════════════════
//  2D СЕЧЕНИЕ (canvas)
// ════════════════════════════════════════════════════════════════════
const cv = document.getElementById('cross2d');
const c2 = cv.getContext('2d');
function fitCanvas() {
    const ratio = window.devicePixelRatio || 1;
    const w = cv.clientWidth, h = cv.clientHeight;
    cv.width = w * ratio; cv.height = h * ratio;
    c2.setTransform(ratio, 0, 0, ratio, 0, 0);
    return { w, h };
}

function drawCross(p) {
    const { w, h } = fitCanvas();
    c2.clearRect(0, 0, w, h);
    const padL = 34, padB = 24, padT = 12, padR = 12;
    const plotW = w - padL - padR, plotH = h - padT - padB;

    if (view2d === 'side') {
        // Оси: X (гор. дальность) → вправо, H (высота) → вверх
        const xMax = Math.ceil((p.rFar + 1) / 2) * 2;
        const yMax = Math.max(2, Math.ceil((zoneTop(p) + 1)));
        const sx = plotW / xMax, sy = plotH / yMax;
        const X = v => padL + v * sx;
        const Y = v => padT + plotH - v * sy;
        drawAxes(xMax, yMax, X, Y, padL, padT, plotH, 'X (км)', 'H (км)');

        // Заливка области сечения
        const Htop = zoneTop(p), Nh = 60;
        c2.beginPath();
        let started = false;
        // внешняя граница снизу вверх
        for (let i = 0; i <= Nh; i++) {
            const hh = (i / Nh) * Htop; const r = radiiAtHeight(hh, p); if (!r) continue;
            const px = X(r.rO), py = Y(hh);
            if (!started) { c2.moveTo(px, py); started = true; } else c2.lineTo(px, py);
        }
        // внутренняя граница сверху вниз
        for (let i = Nh; i >= 0; i--) {
            const hh = (i / Nh) * Htop; const r = radiiAtHeight(hh, p); if (!r) continue;
            c2.lineTo(X(r.rI), Y(hh));
        }
        c2.closePath();
        c2.fillStyle = 'rgba(57, 217, 138, 0.35)';
        c2.fill();
        c2.strokeStyle = '#39d98a'; c2.lineWidth = 1.5; c2.stroke();

        // Подписи параметров
        c2.fillStyle = '#bfe9d2'; c2.font = '10px Segoe UI';
        c2.fillText('R_YY=' + p.rFar, X(p.rFar * 0.62), Y(zoneTop(p) * 0.5));
        c2.fillText('R_JY=' + p.rNear, X(p.rNear + 0.2), Y(0.3));
        c2.fillText('ε=' + p.eMax + '°', X(0.2), Y(zoneTop(p) * 0.32));
        // целевая точка
        plotTargetSide(X, Y, p);
    } else {
        // Вид сверху: горизонтальное сечение на высоте цели (кольцо)
        const r = radiiAtHeight(targetState.h, p);
        const xMax = Math.ceil((p.rFar + 1) / 2) * 2;
        const cx = padL + plotW / 2, cy = padT + plotH / 2;
        const scale = Math.min(plotW, plotH) / 2 / xMax;
        // сетка-круги
        c2.strokeStyle = '#1c2c4e'; c2.lineWidth = 1; c2.fillStyle = '#52709c'; c2.font = '9px Segoe UI';
        for (let rr = 5; rr <= xMax; rr += 5) {
            c2.beginPath(); c2.arc(cx, cy, rr * scale, 0, Math.PI*2); c2.stroke();
            c2.fillText(rr + '', cx + rr*scale - 8, cy - 2);
        }
        c2.fillText('H = ' + targetState.h.toFixed(1) + ' км', padL, padT + 4);
        if (r && r.rO - r.rI > 0.01) {
            c2.beginPath(); c2.arc(cx, cy, r.rO * scale, 0, Math.PI*2);
            c2.arc(cx, cy, r.rI * scale, 0, Math.PI*2, true);
            c2.fillStyle = 'rgba(57, 217, 138, 0.35)'; c2.fill('evenodd');
            c2.strokeStyle = '#39d98a'; c2.lineWidth = 1.5;
            c2.beginPath(); c2.arc(cx, cy, r.rO * scale, 0, Math.PI*2); c2.stroke();
            if (r.rI > 0.02) { c2.beginPath(); c2.arc(cx, cy, r.rI * scale, 0, Math.PI*2); c2.stroke(); }
        } else {
            c2.fillStyle = '#5a6a8a'; c2.fillText('На этой высоте зоны нет', cx - 60, cy);
        }
        // радар + цель (вид сверху)
        c2.fillStyle = '#8ab0ff'; c2.beginPath(); c2.arc(cx, cy, 3, 0, Math.PI*2); c2.fill();
        const tx = cx + targetState.x * scale, tz = cy + targetState.z * scale;
        c2.fillStyle = targetState.inside ? '#6fcf97' : '#ff4466';
        c2.beginPath(); c2.arc(tx, tz, 4, 0, Math.PI*2); c2.fill();
    }
}

function plotTargetSide(X, Y, p) {
    const tx = X(targetState.hd), ty = Y(targetState.h);
    c2.strokeStyle = 'rgba(255,68,102,0.4)'; c2.lineWidth = 1;
    c2.beginPath(); c2.moveTo(X(0), Y(0)); c2.lineTo(tx, ty); c2.stroke();
    c2.fillStyle = targetState.inside ? '#6fcf97' : '#ff4466';
    c2.beginPath(); c2.arc(tx, ty, 4, 0, Math.PI * 2); c2.fill();
}

function drawAxes(xMax, yMax, X, Y, padL, padT, plotH, xLab, yLab) {
    c2.strokeStyle = '#1c2c4e'; c2.lineWidth = 1;
    c2.fillStyle = '#52709c'; c2.font = '9px Segoe UI';
    const xStep = xMax > 16 ? 5 : 2, yStep = yMax > 10 ? 4 : (yMax > 5 ? 2 : 1);
    for (let xv = 0; xv <= xMax; xv += xStep) {
        c2.beginPath(); c2.moveTo(X(xv), Y(0)); c2.lineTo(X(xv), padT); c2.stroke();
        c2.fillText(xv + '', X(xv) - 3, Y(0) + 12);
    }
    for (let yv = 0; yv <= yMax; yv += yStep) {
        c2.beginPath(); c2.moveTo(X(0), Y(yv)); c2.lineTo(X(xMax), Y(yv)); c2.stroke();
        c2.fillText(yv + '', X(0) - 16, Y(yv) + 3);
    }
    c2.fillStyle = '#7f9fcf';
    c2.fillText(xLab, X(xMax) - 30, Y(0) + 20);
    c2.save(); c2.translate(10, padT + 30); c2.rotate(-Math.PI/2); c2.fillText(yLab, 0, 0); c2.restore();
}

// ════════════════════════════════════════════════════════════════════
//  СОСТОЯНИЕ ЦЕЛИ + ПЕРЕСЧЁТ
// ════════════════════════════════════════════════════════════════════
let targetState = { x:0, y:0, z:0, h:0, hd:0, R:0, el:0, inside:false };

function updateTarget() {
    const R = parseFloat(gv('sl-r'));
    const az = parseFloat(gv('sl-az'));
    const el = parseFloat(gv('sl-el'));
    const x = R * Math.cos(deg(el)) * Math.sin(deg(az));
    const y = R * Math.sin(deg(el));
    const z = R * Math.cos(deg(el)) * Math.cos(deg(az));
    const hd = Math.sqrt(x*x + z*z);
    const inside = isInside(R, el, cur);
    targetState = { x, y, z, h:y, hd, R, el, inside };

    targetGroup.position.set(x, y, z);
    const pos = trailGeo.attributes.position;
    pos.array.set([0,0,0, x,y,z]); pos.needsUpdate = true;

    const st = document.getElementById('status'), tx = document.getElementById('status-text');
    st.className = 'target-status ' + (inside ? 'in' : 'out');
    tx.textContent = inside ? '✓ Цель в зоне поражения' : '✗ Цель вне зоны';

    document.getElementById('info-hd').textContent = hd.toFixed(2) + ' km';
    document.getElementById('info-y').textContent = y.toFixed(2) + ' km';
    document.getElementById('info-sr').textContent = R.toFixed(2) + ' km';
    document.getElementById('info-el').textContent = el.toFixed(0) + '°';
}

function refreshAll() {
    buildZone3D(cur);
    document.getElementById('info-ceil').textContent = zoneTop(cur).toFixed(1) + ' km';
    document.getElementById('info-area').textContent =
        crossArea(cur).toFixed(1) + ' km²';
    updateTarget();
    drawCross(cur);
}

// Приближённая площадь вертикального сечения (трапеции)
function crossArea(p) {
    const Htop = zoneTop(p), N = 80; let a = 0;
    for (let i = 0; i < N; i++) {
        const h0 = (i/N)*Htop, h1 = ((i+1)/N)*Htop;
        const r0 = radiiAtHeight(h0,p), r1 = radiiAtHeight(h1,p);
        if (!r0 || !r1) continue;
        const w0 = r0.rO - r0.rI, w1 = r1.rO - r1.rI;
        a += (w0 + w1) / 2 * (h1 - h0);
    }
    return a;
}

// ════════════════════════════════════════════════════════════════════
//  UI
// ════════════════════════════════════════════════════════════════════
const gv = id => document.getElementById(id).value;

function buildSelect() {
    const sel = document.getElementById('zone-select');
    for (const g of ZONES) {
        const og = document.createElement('optgroup'); og.label = g.group;
        for (const z of g.items) {
            const o = document.createElement('option'); o.value = z.id; o.textContent = z.name + ' · ' + z.vm;
            og.appendChild(o);
        }
        sel.appendChild(og);
    }
    sel.addEventListener('change', () => loadZone(sel.value));
}

function loadZone(id) {
    const z = ALL.find(x => x.id === id); if (!z) return;
    const d = DEFAULTS[id];
    cur = { id, rNear:d.rNear, rFar:d.rFar, eMax:d.eMax, hMax:d.hMax };
    setSlider('sl-rnear', d.rNear); setSlider('sl-rfar', d.rFar);
    setSlider('sl-emax', d.eMax); setSlider('sl-hmax', d.hMax);
    document.getElementById('zone-meta').innerHTML =
        `<b>${z.name}</b> · RCS: <b>${z.rcs}</b> · Vm: <b>${z.vm}</b><br>` +
        `R<sub>JY</sub>=${d.rNear} · R<sub>YY</sub>=${d.rFar} км · ε<sub>max</sub>=${d.eMax}° · H<sub>max</sub>=${d.hMax} км`;
    refreshAll();
}

function setSlider(id, val) {
    const sl = document.getElementById(id); sl.value = val;
    document.getElementById(id.replace('sl-', 'v-')).textContent = fmt(id, val);
}
function fmt(id, v) {
    v = parseFloat(v);
    if (id === 'sl-emax' || id === 'sl-az' || id === 'sl-el') return v.toFixed(0) + '°';
    return v.toFixed(1) + ' km';
}

function setupSliders() {
    // Параметры зоны → меняют cur и перестраивают 2D+3D
    const map = { 'sl-rnear':'rNear', 'sl-rfar':'rFar', 'sl-emax':'eMax', 'sl-hmax':'hMax' };
    for (const id in map) {
        const sl = document.getElementById(id);
        sl.addEventListener('input', () => {
            cur[map[id]] = parseFloat(sl.value);
            document.getElementById(id.replace('sl-','v-')).textContent = fmt(id, sl.value);
            if (cur.rNear > cur.rFar) { /* допускаем, зона схлопнется */ }
            refreshAll();
        });
    }
    // Параметры цели → только пересчёт положения
    for (const id of ['sl-r', 'sl-az', 'sl-el']) {
        const sl = document.getElementById(id);
        sl.addEventListener('input', () => {
            document.getElementById(id.replace('sl-','v-')).textContent = fmt(id, sl.value);
            updateTarget(); drawCross(cur);
        });
    }
    document.getElementById('reset-params').addEventListener('click', () => loadZone(cur.id));
    document.getElementById('view-side').addEventListener('click', () => switchView('side'));
    document.getElementById('view-top').addEventListener('click', () => switchView('top'));
}

function switchView(v) {
    view2d = v;
    document.getElementById('view-side').classList.toggle('active', v === 'side');
    document.getElementById('view-top').classList.toggle('active', v === 'top');
    document.getElementById('cross-title').textContent =
        v === 'side' ? '2D · сечение по высоте (H–X)' : '2D · горизонтальное сечение (вид сверху)';
    drawCross(cur);
}

// ── Init ──
buildSelect();
setupSliders();
loadZone('cruise');

window.addEventListener('resize', () => {
    const w = container.clientWidth, h = container.clientHeight;
    camera.aspect = w / h; camera.updateProjectionMatrix(); renderer.setSize(w, h);
    drawCross(cur);
});

const clock = new THREE.Clock();
(function animate() {
    requestAnimationFrame(animate);
    const t = clock.getElapsedTime();
    dish.material.emissiveIntensity = 0.2 + 0.3 * Math.sin(t * 2.5);
    ring.material.emissiveIntensity = 0.3 + 0.5 * Math.sin(t * 2.5);
    ring.rotation.z = t * 1.2;
    targetMesh.material.emissiveIntensity = 0.3 + 0.4 * Math.sin(t * 3);
    controls.update();
    renderer.render(scene, camera);
})();

console.log('🎯 FK-2000: зоны поражения (14 целей) — 2D/3D параметрическая модель загружена.');
