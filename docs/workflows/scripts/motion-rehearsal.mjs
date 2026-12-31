#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const VENDOR_ROOT = path.resolve(__dirname, '../vendor/svg-capture');
const vendorRequire = createRequire(path.join(VENDOR_ROOT, 'package.json'));
const puppeteer = await import(pathToFileURL(vendorRequire.resolve('puppeteer-core')).href).then((m) => m.default ?? m);

function resolveChromeBin() {
  if (process.env.CHROME_BIN && fs.existsSync(process.env.CHROME_BIN)) return process.env.CHROME_BIN;
  for (const p of [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome-stable',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium-browser',
    '/usr/bin/chromium',
    '/opt/google/chrome/google-chrome'
  ]) {
    if (fs.existsSync(p)) return p;
  }
  return process.env.CHROME_BIN || 'google-chrome';
}

function parseArgs(argv) {
  const positional = [];
  const opts = { strict: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--strict') opts.strict = true;
    else if (a === '--select') opts.select = argv[++i];
    else if (a === '--out') opts.out = argv[++i];
    else if (a === '--ms') opts.ms = Number(argv[++i]);
    else if (a === '--every') opts.every = Number(argv[++i]);
    else if (a === '--settle') opts.settle = Number(argv[++i]);
    else if (a === '--width') opts.width = Number(argv[++i]);
    else if (a === '--height') opts.height = Number(argv[++i]);
    else if (a.startsWith('--')) throw new Error(`unknown flag ${a}`);
    else positional.push(a);
  }
  if (!positional[0]) throw new Error('usage: node motion-rehearsal.mjs <url> --select SEL --out DIR --ms N --every MS --settle MS --width W --height H [--strict]');
  opts.url = positional[0];
  for (const key of ['select', 'out', 'ms', 'every', 'settle', 'width', 'height']) {
    if (opts[key] === undefined || Number.isNaN(opts[key])) throw new Error(`missing or invalid --${key}`);
  }
  return opts;
}

function decodePngRgba(buf) {
  const sig = buf.subarray(0, 8);
  if (sig[0] !== 0x89 || sig[1] !== 0x50) throw new Error('not a PNG');
  let pos = 8;
  let width = 0;
  let height = 0;
  const idat = [];
  while (pos < buf.length) {
    const len = buf.readUInt32BE(pos);
    pos += 4;
    const type = buf.toString('ascii', pos, pos + 4);
    pos += 4;
    const data = buf.subarray(pos, pos + len);
    pos += len + 4;
    if (type === 'IHDR') {
      width = data.readUInt32BE(0);
      height = data.readUInt32BE(4);
    } else if (type === 'IDAT') idat.push(data);
    else if (type === 'IEND') break;
  }
  const raw = zlib.inflateSync(Buffer.concat(idat));
  const bytesPerPixel = 4;
  const stride = width * bytesPerPixel;
  const out = Buffer.alloc(width * height * bytesPerPixel);
  let rawPos = 0;
  let outRow = 0;
  const recon = Buffer.alloc(stride);
  const prev = Buffer.alloc(stride);
  while (outRow < height) {
    const filter = raw[rawPos++];
    const row = raw.subarray(rawPos, rawPos + stride);
    rawPos += stride;
    for (let i = 0; i < stride; i++) {
      const left = i >= bytesPerPixel ? recon[i - bytesPerPixel] : 0;
      const up = prev[i];
      const upLeft = i >= bytesPerPixel ? prev[i - bytesPerPixel] : 0;
      let v = row[i];
      if (filter === 1) v = (v + left) & 0xff;
      else if (filter === 2) v = (v + up) & 0xff;
      else if (filter === 3) v = (v + Math.floor((left + up) / 2)) & 0xff;
      else if (filter === 4) {
        const p = left + up - upLeft;
        const pa = Math.abs(p - left);
        const pb = Math.abs(p - up);
        const pc = Math.abs(p - upLeft);
        const pr = pa <= pb && pa <= pc ? left : pb <= pc ? up : upLeft;
        v = (v + pr) & 0xff;
      }
      recon[i] = v;
    }
    recon.copy(out, outRow * stride);
    recon.copy(prev);
    outRow++;
  }
  return { width, height, data: out };
}

function diffFraction(a, b, channelTol = 18) {
  if (a.width !== b.width || a.height !== b.height) return 1;
  const n = a.width * a.height;
  let hit = 0;
  for (let i = 0; i < n; i++) {
    const o = i * 4;
    if (
      Math.abs(a.data[o] - b.data[o]) > channelTol ||
      Math.abs(a.data[o + 1] - b.data[o + 1]) > channelTol ||
      Math.abs(a.data[o + 2] - b.data[o + 2]) > channelTol ||
      Math.abs(a.data[o + 3] - b.data[o + 3]) > channelTol
    ) {
      hit++;
    }
  }
  return hit / n;
}

function median(nums) {
  const s = [...nums].sort((x, y) => x - y);
  const m = Math.floor(s.length / 2);
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}

async function main() {
  const opts = parseArgs(process.argv.slice(2));
  fs.mkdirSync(opts.out, { recursive: true });

  const browser = await puppeteer.launch({
    executablePath: resolveChromeBin(),
    headless: true,
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      `--window-size=${opts.width},${opts.height}`,
      '--hide-scrollbars',
      '--disable-background-timer-throttling',
      '--disable-renderer-backgrounding'
    ],
    defaultViewport: { width: opts.width, height: opts.height, deviceScaleFactor: 1 }
  });

  const samples = [];
  const layoutFindings = [];
  const pixelFindings = [];
  let prevBox = null;
  let prevRgba = null;
  const intervalMs = opts.every;

  try {
    const page = await browser.newPage();
    await page.goto(opts.url, { waitUntil: 'load', timeout: 120000 });
    await page.evaluate(async () => {
      if (window.__readyPromise) await window.__readyPromise;
    });
    await new Promise((r) => setTimeout(r, opts.settle));

    const endAt = Date.now() + opts.ms;
    let idx = 0;
    while (Date.now() < endAt) {
      const box = await page.evaluate((sel) => {
        const el = document.querySelector(sel);
        if (!el) return null;
        const r = el.getBoundingClientRect();
        return { x: r.x, y: r.y, w: r.width, h: r.height };
      }, opts.select);
      if (!box) throw new Error(`selector not found: ${opts.select}`);

      if (prevBox) {
        const dx = Math.max(Math.abs(box.x - prevBox.x), Math.abs(box.y - prevBox.y));
        const dw = Math.abs(box.w - prevBox.w);
        const dh = Math.abs(box.h - prevBox.h);
        if (dx > 0.5 || dw > 0.5 || dh > 0.5) {
          layoutFindings.push({ frame: idx, dx, dw, dh, box, prev: prevBox });
        }
      }
      prevBox = box;

      const shotPath = path.join(opts.out, `frame-${String(idx).padStart(4, '0')}.png`);
      const element = await page.$(opts.select);
      await element.screenshot({ path: shotPath });
      const rgba = decodePngRgba(fs.readFileSync(shotPath));
      samples.push({ idx, shotPath, rgba });

      if (prevRgba) {
        const frac = diffFraction(prevRgba, rgba);
        samples[samples.length - 2].diffNext = frac;
      }
      prevRgba = rgba;
      idx++;
      await new Promise((r) => setTimeout(r, intervalMs));
    }

    const diffs = samples.filter((s) => s.diffNext !== undefined).map((s) => s.diffNext);
    const base = Math.max(0.015, median(diffs) * 3.5);
    const spikeCap = opts.strict ? 0.22 : 0.35;
    samples.forEach((s, i) => {
      if (s.diffNext === undefined) return;
      if (s.diffNext > spikeCap || s.diffNext > base + 0.08) {
        pixelFindings.push({ frame: i, diff: s.diffNext, threshold: Math.min(spikeCap, base + 0.08) });
      }
    });

    const gaps = layoutFindings.length + pixelFindings.length;
    const suiteName = path.basename(opts.out);
    if (opts.strict && gaps > 0) {
      console.error(`motion-rehearsal: FAIL ${suiteName} gaps=${gaps} layout=${layoutFindings.length} pixel=${pixelFindings.length}`);
      for (const f of layoutFindings) console.error('  layout-shift', JSON.stringify(f));
      for (const f of pixelFindings) console.error('  pixel-jump', JSON.stringify(f));
      process.exit(1);
    }
    console.log(`motion-rehearsal: PASS ${suiteName} frames=${samples.length} gaps=${gaps} strict=${opts.strict}`);
  } finally {
    await browser.close();
  }
}

main().catch((err) => {
  console.error(err.message || err);
  process.exit(1);
});