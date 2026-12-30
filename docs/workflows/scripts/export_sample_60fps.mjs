import http from 'node:http';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const WORKFLOW_DIR = path.resolve(__dirname, '..');
const EXAMPLE_DIR = path.join(WORKFLOW_DIR, 'examples', 'cvg-03');
const ANIM_REPO = process.env.DESIGN_OS_SVG_ANIMATION || path.join(os.homedir(), 'Products', 'design-os-svg-animation');

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.woff2': 'font/woff2',
  '.json': 'application/json'
};

async function loadAnimHelpers() {
  const seekMod = await import(pathToFileURL(path.join(ANIM_REPO, 'src', 'capture', 'seek-capture.mjs')).href);
  const cfgMod = await import(pathToFileURL(path.join(ANIM_REPO, 'scripts', 'local-server-config.mjs')).href);
  return { ...seekMod, ...cfgMod };
}

function startStaticServer(rootDir, host, port, resolvePathInsideRoot) {
  const server = http.createServer((req, res) => {
    const filePath = resolvePathInsideRoot(rootDir, req.url || '/');
    if (!filePath || !fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
      res.writeHead(404);
      res.end('Not found');
      return;
    }
    const ext = path.extname(filePath).toLowerCase();
    res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
    fs.createReadStream(filePath).pipe(res);
  });
  return new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(port, host, () => resolve(server));
  });
}

function runCmd(bin, args) {
  return new Promise((resolve, reject) => {
    const child = spawn(bin, args, { stdio: 'inherit' });
    child.once('error', reject);
    child.once('close', code => (code === 0 ? resolve() : reject(new Error(`${bin} exit ${code}`))));
  });
}

async function main() {
  const outMp4 = process.argv[2] || path.join(EXAMPLE_DIR, 'out', 'clip-cvg-thoi-quen-03.mp4');
  const audioWav = process.argv[3] || path.join(EXAMPLE_DIR, 'out', 'audio-master.wav');
  const stageRoot = process.argv[4] || EXAMPLE_DIR;
  const entryRel = process.argv[5] || '/stage/yoga-cvg03.html?t=0';

  if (!fs.existsSync(audioWav)) {
    throw new Error(`Missing audio master WAV: ${audioWav}. Run mix_master_fixed.py first.`);
  }
  const seqCheck = path.join(stageRoot, 'stage', 'media', 'seq', 'clip1', 'f0000.jpg');
  if (!fs.existsSync(seqCheck)) {
    throw new Error(`Missing extracted frame sequence (${seqCheck}). Run scripts/extract_clip_sequences.sh first.`);
  }

  const { exportPage, ffmpegBin, LOCAL_SERVER_HOST, LOCAL_SERVER_PORT, LOCAL_SERVER_ORIGIN, resolvePathInsideRoot } =
    await loadAnimHelpers();

  fs.mkdirSync(path.dirname(outMp4), { recursive: true });
  const silentMp4 = outMp4.replace(/\.mp4$/, '.silent.pending.mp4');
  const server = await startStaticServer(stageRoot, LOCAL_SERVER_HOST, LOCAL_SERVER_PORT, resolvePathInsideRoot);

  try {
    const url = `${LOCAL_SERVER_ORIGIN}${entryRel}`;
    console.log(`Rendering 900 frames from ${url} ...`);
    await exportPage({
      url,
      durationS: 15.0,
      outPath: silentMp4,
      fps: 60,
      width: 1080,
      height: 1920,
      motionBlur: false,
      cutTimesS: [3.93737, 7.87474, 11.81211]
    });
  } finally {
    await new Promise(resolve => server.close(resolve));
  }

  console.log('Converting full-range yuvj420p -> limited Rec.709 BT.709 yuv420p and muxing audio...');
  const pendingFinal = outMp4.replace(/\.mp4$/, '.pending.mp4');
  await runCmd(ffmpegBin(), [
    '-y',
    '-i', silentMp4,
    '-i', audioWav,
    '-map', '0:v:0',
    '-map', '1:a:0',
    '-vf', 'scale=in_range=pc:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,format=yuv420p',
    '-c:v', 'libx264',
    '-profile:v', 'high',
    '-level', '4.2',
    '-pix_fmt', 'yuv420p',
    '-crf', '15',
    '-preset', 'slow',
    '-x264-params', 'colorprim=bt709:transfer=bt709:colormatrix=bt709',
    '-color_primaries', 'bt709',
    '-color_trc', 'bt709',
    '-colorspace', 'bt709',
    '-color_range', 'tv',
    '-map_metadata', '-1',
    '-c:a', 'aac',
    '-b:a', '192k',
    '-ar', '48000',
    '-movflags', '+faststart',
    '-shortest',
    pendingFinal
  ]);
  fs.rmSync(silentMp4, { force: true });
  fs.renameSync(pendingFinal, outMp4);
  console.log('Export complete:', outMp4);
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
