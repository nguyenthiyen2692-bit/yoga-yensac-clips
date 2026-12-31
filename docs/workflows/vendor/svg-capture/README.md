# SVG capture bundle (vendored)

Minimal headless **60fps seek + FFmpeg pipe** helpers from [jangtrinh/design-os-svg-animation](https://github.com/jangtrinh/design-os-svg-animation) (`scripts/local-server-config.mjs`, `scripts/css-motion-clock.mjs`, `scripts/video-encoder-pipe.mjs`). Full checkout is **not** vendored here; use `docs/workflows/scripts/setup-design-os-repos.sh` when you need promo pages, skills, or gate scripts.

## License / attribution

Upstream files are **PolyForm Shield 1.0.0** (source-available). See upstream [LICENSE](https://github.com/jangtrinh/design-os-svg-animation/blob/main/LICENSE). Do not resell or ship a competing product built from these scripts.

## Install (capture only)

```sh
cd docs/workflows/vendor/svg-capture
npm install
```

Optional dependency: **`puppeteer-core`** (same install). You still need a local **Google Chrome** binary (`CHROME_BIN`) and **ffmpeg** on `PATH` (or `FFMPEG_BIN`).

## Layout

| Path | Role |
| --- | --- |
| `src/capture/seek-capture.mjs` | `exportPage({ url, durationS, outPath, fps, width, height, motionBlur, cutTimesS })`, `ffmpegBin()` |
| `scripts/local-server-config.mjs` | Static server port `127.0.0.1:4323`, `resolvePathInsideRoot` |
| `scripts/css-motion-clock.mjs` | Deterministic CSS animation clock for seek capture |
| `scripts/video-encoder-pipe.mjs` | MJPEG stdin → H.264 via ffmpeg |

`docs/workflows/scripts/export_sample_60fps.mjs` defaults `DESIGN_OS_SVG_ANIMATION` to this folder (override with env var for a full upstream checkout).