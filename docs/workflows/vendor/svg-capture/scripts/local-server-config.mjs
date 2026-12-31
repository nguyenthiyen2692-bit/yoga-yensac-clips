import fs from 'fs';
import path from 'path';

export const LOCAL_SERVER_PORT = 4323;
export const LOCAL_SERVER_HOST = '127.0.0.1';
export const LOCAL_SERVER_ORIGIN = `http://${LOCAL_SERVER_HOST}:${LOCAL_SERVER_PORT}`;

export const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.ts': 'text/plain; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.gif': 'image/gif',
  '.svg': 'image/svg+xml',
  '.mp4': 'video/mp4',
  '.wasm': 'application/wasm',
  '.woff2': 'font/woff2',
  '.ttf': 'font/ttf'
};

export function resolvePathInsideRoot(rootDir, requestUrl) {
  let urlPath;
  try {
    urlPath = decodeURIComponent(String(requestUrl).split('?')[0].split('#')[0]);
  } catch {
    return null;
  }
  if (urlPath.includes('\0')) return null;

  const root = path.resolve(rootDir);
  const candidate = path.resolve(root, '.' + path.posix.normalize('/' + urlPath));
  const relative = path.relative(root, candidate);
  if (relative.startsWith('..') || path.isAbsolute(relative)) return null;
  return candidate;
}

export function resolveCheckoutFile(checkoutRoot, requestUrl) {
  for (const rootDir of [path.join(checkoutRoot, 'promo'), checkoutRoot]) {
    const target = resolvePathInsideRoot(rootDir, requestUrl);
    if (target && fs.existsSync(target) && fs.statSync(target).isFile()) return target;
  }
  return null;
}