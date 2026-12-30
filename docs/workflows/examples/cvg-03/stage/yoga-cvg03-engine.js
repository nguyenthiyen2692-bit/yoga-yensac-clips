import {
  sampleHyperFrameProgress,
  sampleHyperFrameSpring,
  HYPERFRAMES_SPRING
} from '../shared/hyperframes-motion-presets.mjs';

const W = 1080;
const H = 1920;
const DURATION = 15.0;

// Locked audio master bar grid cuts (measured by music-grid.py, 0.000 ms offset)
const T1 = 3.93737;
const T2 = 7.87474;
const T3 = 11.81211;

const CLIP1_COUNT = 96; // 0.25s .. 4.25s @ 24fps
const CLIP2_COUNT = 66; // 0.00s .. 2.75s @ 24fps (calm eye-level raise before head-tilt)

const COLORS = {
  paper: '#fbf8f2',
  ink: '#1c232b',
  white: '#fbf8f2',
  mist: '#b9cfc6',
  mistPale: '#cfdfd8',
  peach: '#f1cfc5',
  seal: '#c8402b'
};

const SVG_NS = 'http://www.w3.org/2000/svg';
const $ = id => document.getElementById(id);

const canvas = $('bg-canvas');
const ctx = canvas.getContext('2d', { alpha: false });
ctx.imageSmoothingEnabled = true;
ctx.imageSmoothingQuality = 'high';

const scrimEl = $('photo-scrim');
const fanLayer = $('fan-layer');
const fanBladesGroup = $('fan-blades-group');
const spineActiveLine = $('spine-active-line');
const spineHeadDot = $('spine-head-dot');
const crimsonPeg = $('crimson-peg');
const frontType = $('front-type');
const endLayer = $('end-layer');
const endSymbolImg = $('end-symbol-img');
const endTitle = $('end-title');
const endSubtitle = $('end-subtitle');
const endRule = $('end-rule');
const endSafety = $('end-safety');
const endAiNote = $('end-ai-note');
const openerVeil = $('opener-veil');
const fadeVeil = $('fade-veil');

const clamp = (v, min = 0, max = 1) => Math.max(min, Math.min(max, v));
const pad = n => String(n).padStart(4, '0');
const out5 = x => 1 - (1 - clamp(x)) ** 5;
const in3 = x => clamp(x) ** 3;
const graphemeSegmenter = new Intl.Segmenter('vi', { granularity: 'grapheme' });

// NFC-safe & Vietnamese-diacritic-safe Kinetic Word (derived from NodeStack Word class)
class KineticWord {
  constructor(text, { size, weight = 600, track = -0.03, color = COLORS.white, align = 'l', tabular = false }) {
    const normalized = String(text).normalize('NFC');
    this.text = normalized;
    this.size = size;
    this.align = align;

    this.el = document.createElement('div');
    this.el.className = 'w';
    this.el.style.cssText = [
      `font-size:${size}px`,
      `font-weight:${weight}`,
      `letter-spacing:${track}em`,
      `color:${color}`,
      tabular ? 'font-variant-numeric:tabular-nums' : '',
      'visibility:hidden'
    ].filter(Boolean).join(';');

    const measureSpan = document.createElement('span');
    measureSpan.textContent = normalized;
    this.el.appendChild(measureSpan);
    frontType.appendChild(this.el);

    const glyphs = Array.from(graphemeSegmenter.segment(normalized), s => s.segment);
    const range = document.createRange();
    const textNode = measureSpan.firstChild;
    const baseLeft = measureSpan.getBoundingClientRect().left;

    let offset = 0;
    const positions = glyphs.map(g => {
      range.setStart(textNode, offset);
      range.setEnd(textNode, offset + g.length);
      offset += g.length;
      return range.getBoundingClientRect().left - baseLeft;
    });

    this.width = measureSpan.getBoundingClientRect().width;
    measureSpan.remove();

    this.glyphNodes = positions.map((leftX, idx) => {
      const span = document.createElement('i');
      span.textContent = glyphs[idx];
      span.style.left = `${leftX}px`;
      this.el.appendChild(span);
      return span;
    });
  }

  at(x, y) {
    this.x = this.align === 'r' ? x - this.width : this.align === 'c' ? x - this.width / 2 : x;
    this.y = y;
    return this;
  }

  put(dx = 0, dy = 0) {
    this.el.style.visibility = 'visible';
    this.el.style.transform = `translate3d(${(this.x + dx).toFixed(2)}px, ${(this.y - this.size * 0.86 + dy).toFixed(2)}px, 0)`;
    return this;
  }

  hide() {
    this.el.style.visibility = 'hidden';
    this.el.style.clipPath = 'none';
    this.glyphNodes.forEach(node => {
      node.style.transform = 'none';
    });
    return this;
  }

  // Generous clip box prevents shaving uppercase Vietnamese circumflex/horns and under-dots
  clip(top = -0.34, bottom = -0.28) {
    const s = this.size;
    this.el.style.width = `${this.width}px`;
    this.el.style.height = `${s}px`;
    this.el.style.clipPath = `inset(${top * s}px ${-s * 0.14}px ${bottom * s}px ${-s * 0.14}px)`;
  }

  rise(t, a, b, { stag = 0.02, dur = 0.48, gone = 0.22 } = {}) {
    if (t < a || t >= b) return this.hide();
    this.put();
    this.clip();
    const maxUp = Math.max(this.size * 0.9, this.y - this.size * 0.88 - 8);
    const travel = Math.min(this.size * 1.45, maxUp);
    const exitDur = Math.max(0.05, gone - 0.02);
    this.glyphNodes.forEach((node, idx) => {
      const enterU = out5((t - a - idx * stag) / dur);
      const exitU = gone > 0 ? in3((t - (b - gone) - idx * 0.004) / exitDur) : 0;
      const offsetY = (1 - enterU) * Math.min(this.size * 1.45, 1910 - this.y) - exitU * (travel * 0.45);
      node.style.transform = `translate3d(0, ${offsetY.toFixed(2)}px, 0)`;
      node.style.opacity = String(clamp(1 - exitU * 1.65));
    });
    return this;
  }

  measureBounds() {
    if (this.el.style.visibility !== 'visible') return null;
    const rects = this.glyphNodes.map(n => n.getBoundingClientRect());
    return {
      text: this.text,
      l: Math.round(Math.min(...rects.map(r => r.left))),
      r: Math.round(Math.max(...rects.map(r => r.right))),
      t: Math.round(Math.min(...rects.map(r => r.top))),
      b: Math.round(Math.max(...rects.map(r => r.bottom)))
    };
  }
}

// Build bare Quat Giay ribs centered at (284, 1188), radius 548px
const FAN_PIVOT_X = 284;
const FAN_PIVOT_Y = 1188;
const FAN_RIB_COUNT = 9;
const FAN_RADIUS = 548;
const FAN_ARC_SPREAD = 5.5;

function buildFanRibs() {
  const sectors = [];
  for (let i = 0; i < FAN_RIB_COUNT; i++) {
    const g = document.createElementNS(SVG_NS, 'g');
    const wedge = document.createElementNS(SVG_NS, 'path');
    const halfDeg = (FAN_ARC_SPREAD / 2) * (Math.PI / 180);
    const rOuter = FAN_RADIUS;
    const rInner = 40;
    const x1 = -Math.sin(halfDeg) * rOuter;
    const y1 = -Math.cos(halfDeg) * rOuter;
    const x2 = Math.sin(halfDeg) * rOuter;
    const y2 = -Math.cos(halfDeg) * rOuter;
    const ix1 = -Math.sin(halfDeg) * rInner;
    const iy1 = -Math.cos(halfDeg) * rInner;
    const ix2 = Math.sin(halfDeg) * rInner;
    const iy2 = -Math.cos(halfDeg) * rInner;

    const d = [
      `M ${ix1.toFixed(2)} ${iy1.toFixed(2)}`,
      `L ${x1.toFixed(2)} ${y1.toFixed(2)}`,
      `A ${rOuter} ${rOuter} 0 0 1 ${x2.toFixed(2)} ${y2.toFixed(2)}`,
      `L ${ix2.toFixed(2)} ${iy2.toFixed(2)}`,
      'Z'
    ].join(' ');
    wedge.setAttribute('d', d);

    const tRatio = i / (FAN_RIB_COUNT - 1);
    const fill = tRatio < 0.35 ? COLORS.mist : tRatio < 0.65 ? COLORS.mistPale : COLORS.peach;
    wedge.setAttribute('fill', fill);
    wedge.setAttribute('fill-opacity', '0.94');
    wedge.setAttribute('stroke', COLORS.ink);
    wedge.setAttribute('stroke-width', '2.2');
    wedge.setAttribute('stroke-linejoin', 'round');

    const rib = document.createElementNS(SVG_NS, 'line');
    rib.setAttribute('x1', '0');
    rib.setAttribute('y1', '-32');
    rib.setAttribute('x2', '0');
    rib.setAttribute('y2', String(-(rOuter - 16)));
    rib.setAttribute('stroke', COLORS.ink);
    rib.setAttribute('stroke-opacity', '0.42');
    rib.setAttribute('stroke-width', '1.6');
    rib.setAttribute('stroke-linecap', 'round');

    g.appendChild(wedge);
    g.appendChild(rib);
    fanBladesGroup.appendChild(g);
    sectors.push({ g });
  }
  return sectors;
}

const fanSectors = buildFanRibs();

const imageCache = new Map();
function loadImage(src) {
  let entry = imageCache.get(src);
  if (!entry) {
    const img = new Image();
    img.src = src;
    entry = img.decode().then(() => img);
    imageCache.set(src, entry);
  }
  return entry;
}

function drawBlendedClipFrame(imgA, imgB, alpha, zoom = 1.0) {
  const sw = imgA.naturalWidth / zoom;
  const sh = imgA.naturalHeight / zoom;
  const sx = (imgA.naturalWidth - sw) * 0.46;
  const sy = (imgA.naturalHeight - sh) * 0.22;

  ctx.globalAlpha = 1;
  ctx.drawImage(imgA, sx, sy, sw, sh, 0, 0, W, H);
  if (imgB && alpha > 0.005) {
    ctx.globalAlpha = alpha;
    ctx.drawImage(imgB, sx, sy, sw, sh, 0, 0, W, H);
    ctx.globalAlpha = 1;
  }
}

function drawPaperBackdrop(warmWash = 0) {
  ctx.fillStyle = COLORS.paper;
  ctx.fillRect(0, 0, W, H);
  if (warmWash > 0) {
    const grad = ctx.createRadialGradient(W * 0.5, H * 0.34, 40, W * 0.5, H * 0.34, 820);
    grad.addColorStop(0, `rgba(207, 223, 216, ${0.34 * warmWash})`);
    grad.addColorStop(1, 'rgba(251, 248, 242, 0)');
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, W, H);
  }
}

let words;
let allWords = [];

function initWords() {
  const M = 108;
  words = {
    b1a: new KineticWord('Màn hình', { size: 120, weight: 600, track: -0.03, color: COLORS.white }).at(M, 1396),
    b1b: new KineticWord('quá thấp?', { size: 120, weight: 600, track: -0.03, color: COLORS.white }).at(M, 1534),
    b2deg: new KineticWord('88°', { size: 210, weight: 600, track: -0.02, color: COLORS.ink, tabular: true }).at(M, 424),
    b2line: new KineticWord('Tăng tải gáy.', { size: 108, weight: 600, track: -0.03, color: COLORS.ink }).at(M, 1492),
    b3a: new KineticWord('Nâng tầm mắt.', { size: 122, weight: 600, track: -0.03, color: COLORS.white }).at(M, 1492),
    b3b: new KineticWord('Thu nhẹ cằm.', { size: 122, weight: 600, track: -0.03, color: COLORS.white }).at(M, 1492),
    b3c: new KineticWord('Vai thả mềm.', { size: 122, weight: 600, track: -0.03, color: COLORS.white }).at(M, 1492)
  };
  allWords = Object.values(words);
}

function updateFanGraphic(localT) {
  const openU = sampleHyperFrameProgress(localT, 0.14, 2.08);
  const maxDeg = 45 * openU;

  fanSectors.forEach((sec, idx) => {
    const frac = idx / (FAN_RIB_COUNT - 1);
    const angleDeg = frac * maxDeg;
    const vis = clamp((openU * 1.25 - frac * 0.25) * 4);
    sec.g.setAttribute('transform', `translate(${FAN_PIVOT_X}, ${FAN_PIVOT_Y}) rotate(${angleDeg.toFixed(3)})`);
    sec.g.setAttribute('opacity', vis.toFixed(3));
  });

  const rad = (maxDeg * Math.PI) / 180;
  const tipLen = 556;
  const hx = FAN_PIVOT_X + Math.sin(rad) * tipLen;
  const hy = FAN_PIVOT_Y - Math.cos(rad) * tipLen;
  spineActiveLine.setAttribute('x2', hx.toFixed(2));
  spineActiveLine.setAttribute('y2', hy.toFixed(2));
  spineHeadDot.setAttribute('cx', hx.toFixed(2));
  spineHeadDot.setAttribute('cy', hy.toFixed(2));

  const pegLen = 590;
  const px = FAN_PIVOT_X + Math.sin(rad) * pegLen;
  const py = FAN_PIVOT_Y - Math.cos(rad) * pegLen;
  const pegDt = Math.max(0, localT - 1.85);
  const pegScale = pegDt > 0 ? 1 + 0.14 * (pegDt / 0.12) * Math.exp(1 - pegDt / 0.12) : 1;
  crimsonPeg.setAttribute(
    'transform',
    `translate(${px.toFixed(2)}, ${py.toFixed(2)}) rotate(${maxDeg.toFixed(2)}) scale(${pegScale.toFixed(3)})`
  );

  return Math.round(maxDeg);
}

function setLiveDegText(degInt) {
  const s = String(degInt).padStart(2, '0');
  words.b2deg.glyphNodes[0].textContent = s[0];
  words.b2deg.glyphNodes[1].textContent = s[1];
  words.b2deg.glyphNodes[2].textContent = '°';
}

let readyResolve;
window.__readyPromise = new Promise(resolve => {
  readyResolve = resolve;
});
window.__duration = DURATION;

window.__seekToTime = async function (rawTime) {
  const t = clamp(Number(rawTime) || 0, 0, DURATION);
  allWords.forEach(w => w.hide());

  openerVeil.style.opacity = t <= 0.001 ? '1' : String(1 - sampleHyperFrameProgress(t, 0.001, 0.16));
  fadeVeil.style.opacity = t >= 14.48 ? String(sampleHyperFrameProgress(t, 14.48, 14.96)) : '0';

  if (t < T1) {
    scrimEl.style.opacity = '1';
    fanLayer.style.visibility = 'hidden';
    endLayer.style.visibility = 'hidden';

    const localT = t;
    const pos = clamp(localT / T1) * (CLIP1_COUNT - 1);
    const i0 = Math.floor(pos);
    const i1 = Math.min(CLIP1_COUNT - 1, i0 + 1);
    const [im0, im1] = await Promise.all([
      loadImage(`media/seq/clip1/f${pad(i0)}.jpg`),
      loadImage(`media/seq/clip1/f${pad(i1)}.jpg`)
    ]);
    const pushZoom = 1.0 + 0.035 * sampleHyperFrameProgress(localT, 0, T1);
    drawBlendedClipFrame(im0, im1, pos - i0, pushZoom);

    words.b1a.rise(t, 0.24, T1, { stag: 0.022, dur: 0.48, gone: 0.24 });
    words.b1b.rise(t, 0.54, T1, { stag: 0.024, dur: 0.50, gone: 0.24 });
  } else if (t < T2) {
    scrimEl.style.opacity = '0';
    fanLayer.style.visibility = 'visible';
    endLayer.style.visibility = 'hidden';
    drawPaperBackdrop(0);

    const localT = t - T1;
    const degInt = updateFanGraphic(localT);
    const fanIn = sampleHyperFrameSpring(localT + 0.04, 0, ...HYPERFRAMES_SPRING.soft);
    fanLayer.style.opacity = String(clamp(fanIn * 1.4));

    words.b2deg.rise(t, T1 + 0.04, T2, { stag: 0.02, dur: 0.42, gone: 0.22 });
    setLiveDegText(degInt);
    words.b2line.rise(t, 5.24, T2, { stag: 0.018, dur: 0.46, gone: 0.22 });
  } else if (t < T3) {
    scrimEl.style.opacity = '1';
    fanLayer.style.visibility = 'hidden';
    endLayer.style.visibility = 'hidden';

    const localT = t - T2;
    const dur = T3 - T2;
    const pos = clamp(localT / dur) * (CLIP2_COUNT - 1);
    const i0 = Math.floor(pos);
    const i1 = Math.min(CLIP2_COUNT - 1, i0 + 1);
    const [im0, im1] = await Promise.all([
      loadImage(`media/seq/clip2/f${pad(i0)}.jpg`),
      loadImage(`media/seq/clip2/f${pad(i1)}.jpg`)
    ]);
    const pushZoom = 1.0 + 0.035 * sampleHyperFrameProgress(localT, 0, dur);
    drawBlendedClipFrame(im0, im1, pos - i0, pushZoom);

    words.b3a.rise(t, T2 + 0.02, 9.26, { stag: 0.018, dur: 0.40, gone: 0.20 });
    words.b3b.rise(t, 9.24, 10.54, { stag: 0.018, dur: 0.38, gone: 0.20 });
    words.b3c.rise(t, 10.52, T3, { stag: 0.018, dur: 0.40, gone: 0.22 });
  } else {
    scrimEl.style.opacity = '0';
    fanLayer.style.visibility = 'hidden';
    endLayer.style.visibility = 'visible';
    drawPaperBackdrop(0.85);

    const localT = t - T3;
    const markU = sampleHyperFrameSpring(localT, 0.02, ...HYPERFRAMES_SPRING.soft);
    const titleU = sampleHyperFrameProgress(localT, 0.08, 0.56);
    const metaU = sampleHyperFrameProgress(localT, 0.24, 0.72);

    endSymbolImg.style.opacity = String(clamp(markU * 1.4));
    endSymbolImg.style.transform = `translate3d(-50%, ${((1 - markU) * 24).toFixed(2)}px, 0) scale(${(0.95 + 0.05 * markU).toFixed(4)})`;

    [endTitle, endSubtitle].forEach(el => {
      el.style.opacity = String(titleU);
      el.style.transform = `translate3d(0, ${((1 - titleU) * 24).toFixed(2)}px, 0)`;
    });

    endRule.style.opacity = String(metaU);
    [endSafety, endAiNote].forEach(el => {
      el.style.opacity = String(metaU);
      el.style.transform = `translate3d(0, ${((1 - metaU) * 16).toFixed(2)}px, 0)`;
    });
  }

  return true;
};

window.__fits = () => allWords.map(w => w.measureBounds()).filter(Boolean);

async function bootstrap() {
  // Load initial frame and fonts cleanly so first paint/goto is instant
  await Promise.all([
    document.fonts.ready,
    endSymbolImg.decode().catch(() => {}),
    loadImage('media/seq/clip1/f0000.jpg'),
    loadImage('media/seq/clip2/f0000.jpg')
  ]);
  initWords();

  const params = new URLSearchParams(location.search);
  const startT = clamp(Number(params.get('t') || 0), 0, DURATION);
  await window.__seekToTime(startT);
  document.body.dataset.ready = '1';
  readyResolve(true);

  // Warm remaining frames asynchronously without blocking load event
  for (let i = 1; i < CLIP1_COUNT; i++) loadImage(`media/seq/clip1/f${pad(i)}.jpg`).catch(() => {});
  for (let i = 1; i < CLIP2_COUNT; i++) loadImage(`media/seq/clip2/f${pad(i)}.jpg`).catch(() => {});

  if (params.get('autoplay') === 'true') {
    let originMs = null;
    let busy = false;
    const tick = async nowMs => {
      if (originMs === null) originMs = nowMs;
      if (!busy) {
        busy = true;
        try {
          const playT = (startT + (nowMs - originMs) / 1000) % DURATION;
          await window.__seekToTime(playT);
        } finally {
          busy = false;
        }
      }
      requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  }
}

bootstrap();
