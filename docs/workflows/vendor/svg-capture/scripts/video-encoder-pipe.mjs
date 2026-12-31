import { spawn, spawnSync } from 'node:child_process';
import { once } from 'node:events';
import fs from 'node:fs';
import path from 'node:path';

const HOMEBREW_FFMPEG = '/opt/homebrew/bin/ffmpeg';

export function ffmpegBin() {
  return process.env.FFMPEG_BIN || (fs.existsSync(HOMEBREW_FFMPEG) ? HOMEBREW_FFMPEG : 'ffmpeg');
}

export function assertFfmpeg(bin = ffmpegBin()) {
  const probe = spawnSync(bin, ['-version'], { stdio: 'ignore' });
  if (probe.error || probe.status !== 0) {
    throw new Error(`ffmpeg does not run (${bin}). Install ffmpeg, or set FFMPEG_BIN to its path.`);
  }
}

export function pendingPathFor(outPath) {
  const { dir, name, ext } = path.parse(outPath);
  return path.join(dir, `${name}.pending${ext}`);
}

export function openEncoder(bin, argsFor, outPath) {
  const pending = pendingPathFor(outPath);
  const child = spawn(bin, argsFor(pending), { stdio: ['pipe', 'ignore', 'pipe'] });
  let log = '';
  let failure = null;
  let stopped = false;
  child.stderr.on('data', (chunk) => {
    log = (log + chunk).slice(-3000);
  });
  child.stdin.on('error', () => {});
  const closed = new Promise((resolve) => {
    child.once('error', (error) => {
      failure ??= new Error(`ffmpeg failed to start (${bin}): ${error.message}`);
      stopped = true;
      resolve();
    });
    child.once('close', (code, signal) => {
      if (code !== 0) failure ??= new Error(`ffmpeg exited with ${signal ? `signal ${signal}` : `code ${code}`}: ${log.trim()}`);
      stopped = true;
      resolve();
    });
  });
  const assertReading = () => {
    if (failure) throw failure;
    if (stopped) throw new Error('ffmpeg finished before every frame was written; check that the audio track is not shorter than the video');
  };

  return {
    async write(frame) {
      assertReading();
      if (!child.stdin.write(frame)) await Promise.race([once(child.stdin, 'drain').catch(() => closed), closed]);
      assertReading();
    },
    async finish() {
      child.stdin.end();
      await closed;
      if (failure) throw failure;
      fs.renameSync(pending, outPath);
    },
    async abort() {
      child.stdin.destroy();
      child.kill('SIGKILL');
      await closed;
      fs.rmSync(pending, { force: true });
    }
  };
}