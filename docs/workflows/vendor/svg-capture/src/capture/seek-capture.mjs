import fs from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { seekPageToTimeSource } from '../../scripts/css-motion-clock.mjs';
import { assertFfmpeg, ffmpegBin, openEncoder } from '../../scripts/video-encoder-pipe.mjs';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const vendorRequire = createRequire(path.join(__dirname, '../../package.json'));
const puppeteer = await import(pathToFileURL(vendorRequire.resolve('puppeteer-core')).href).then((m) => m.default ?? m);

export { ffmpegBin, assertFfmpeg };

const HOMEBREW_CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

function resolveChromeBin() {
  const fromEnv = process.env.CHROME_BIN;
  if (fromEnv && fs.existsSync(fromEnv)) return fromEnv;
  const candidates = [
    HOMEBREW_CHROME,
    '/usr/bin/google-chrome-stable',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium-browser',
    '/usr/bin/chromium',
    '/opt/google/chrome/google-chrome'
  ];
  return candidates.find((p) => fs.existsSync(p)) || fromEnv || 'google-chrome';
}

async function assertSeekable(page, url) {
  const response = await page.goto(url, { waitUntil: 'load', timeout: 120000 });
  if (!response?.ok()) throw new Error(`${url}: HTTP ${response?.status()}`);
  const seekable = await page.evaluate(() => typeof (window.seek ?? window.__seekToTime) === 'function');
  if (!seekable) throw new Error(`${url} exposes neither window.seek nor window.__seekToTime`);
  await page.evaluate(async () => {
    if (window.__readyPromise) await window.__readyPromise;
  });
}

export async function exportPage({
  url,
  durationS,
  outPath,
  fps = 60,
  width = 1920,
  height = 1080,
  motionBlur = false,
  cutTimesS = []
}) {
  assertFfmpeg();
  const chromeBin = resolveChromeBin();
  if (!fs.existsSync(chromeBin)) {
    throw new Error(`Chrome not found at ${chromeBin}. Set CHROME_BIN to your Google Chrome binary.`);
  }

  const subframes = motionBlur ? 3 : 1;
  const captureFps = fps * subframes;
  const totalSubframes = Math.round(durationS * fps) * subframes;
  const weights = subframes === 3 ? '1 2 1' : Array.from({ length: subframes }, () => '1').join(' ');
  const vfFilter =
    subframes > 1 ? ['-vf', `tmix=frames=${subframes}:weights='${weights}',fps=${fps}`] : [];

  const ffmpegArgs = (videoPath) => [
    '-y',
    '-f',
    'image2pipe',
    '-vcodec',
    'mjpeg',
    '-r',
    String(captureFps),
    '-i',
    '-',
    '-f',
    'lavfi',
    '-i',
    'anullsrc=channel_layout=stereo:sample_rate=44100',
    ...vfFilter,
    '-c:v',
    'libx264',
    '-profile:v',
    'high',
    '-level',
    '4.2',
    '-pix_fmt',
    'yuvj420p',
    '-preset',
    'fast',
    '-crf',
    '17',
    '-c:a',
    'aac',
    '-b:a',
    '128k',
    '-ar',
    '44100',
    '-shortest',
    '-movflags',
    '+faststart',
    videoPath
  ];

  const browser = await puppeteer.launch({
    executablePath: resolveChromeBin(),
    headless: true,
    args: [
      '--no-sandbox',
      '--disable-setuid-sandbox',
      '--disable-gpu',
      `--window-size=${width},${height}`,
      '--hide-scrollbars',
      '--disable-background-timer-throttling',
      '--disable-backgrounding-occluded-windows',
      '--disable-renderer-backgrounding'
    ],
    defaultViewport: { width, height, deviceScaleFactor: 1 }
  });

  const encoder = openEncoder(ffmpegBin(), ffmpegArgs, outPath);
  const cuts = [...cutTimesS].sort((a, b) => a - b);

  try {
  const page = await browser.newPage();
  await page.evaluateOnNewDocument(seekPageToTimeSource);
  await assertSeekable(page, url);

  const stageOk = await page.evaluate(
    (w, h) => {
      const frame = ['video-stage-frame', 'video-stage', 'stage']
        .map((id) => document.getElementById(id))
        .find(Boolean);
      if (!frame) return 'no stage element';
      const { x, y, width, height } = frame.getBoundingClientRect();
      return [x, y, width, height].map(Math.round).join(',');
    },
    width,
    height
  );
  const viewport = `0,0,${width},${height}`;
  if (stageOk !== viewport) {
    throw new Error(`${url}: the stage is at ${stageOk}, not ${viewport}, so the video would be cropped`);
  }

  for (let sf = 0; sf < totalSubframes; sf++) {
    const timeSec = sf / captureFps;
    await page.evaluate(
      async (t, cutList) => {
        await seekPageToTime(t, cutList);
      },
      timeSec,
      cuts
    );
    const buf = await page.screenshot({ type: 'jpeg', quality: 96 });
    await encoder.write(buf);
    if (sf % (captureFps * 2) === 0 || sf === totalSubframes - 1) {
      const progress = (((sf + 1) / totalSubframes) * 100).toFixed(1);
      process.stdout.write(`\r  [${sf + 1}/${totalSubframes}] ${progress}%`);
    }
  }
  process.stdout.write('\n');
  await encoder.finish();
  } catch (err) {
    await encoder.abort();
    throw err;
  } finally {
    await browser.close();
  }
}