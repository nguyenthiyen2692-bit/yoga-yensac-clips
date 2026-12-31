# Film workflow tool inventory (6 tiers)

Reference for **yoga-yensac-clips** CVG pipeline (`G0–G10`). Paths are repo-relative unless marked **external**.

**clips `main` SHA:** `a4d4b4f` (vendored svg-capture + motion-rehearsal; follow-up doc stamps on `main`).

| Tier | Layer | In-repo path | External install / user action |
| --- | --- | --- | --- |
| **1** | OPC copy & VO script gate | `scripts/lint-copy.py`, `docs/workflows/scripts/vo-vietnamese-gate.py` | `design-os-vietnamese` (`vi-validate-copy`) optional |
| **2** | Music + bar grid | `docs/workflows/scripts/music-grid.py` (vendored substitute) | **`flowmusic-cli`**: `uv tool install "flowmusic-cli[game]"`; **`flowmusic auth login`** (user) |
| **3** | TTS + mix | `docs/workflows/scripts/tts-elevenlabs.sh`, `mix_master_fixed.py` | **ElevenLabs**: API key in `~/.config/elevenlabs/.env` only; **`pip install -r docs/workflows/requirements-workflow.txt`** for mix (`numpy`) |
| **4** | Keyframe / Veo video | — | **`gflow-cli`**: `uv tool install --from "git+https://github.com/ffroliva/gflow-cli" "gflow-cli[tts]" --with pillow`; **`gflow auth login`** |
| **5** | Design system + 60fps stage | `docs/workflows/examples/cvg-03/shared/hyperframes-motion-presets.mjs`; vendored `docs/workflows/vendor/svg-capture/src/capture/seek-capture.mjs` | **`ease-design`**; `bash docs/workflows/scripts/setup-design-os-repos.sh` clones pinned `design-os`, `design-os-brand`, `design-os-svg-animation`, `design-os-vietnamese` (see `external-repos.lock.json`); **Quạt Giấy-only tokens:** [yoga-yensac-brand](https://github.com/nguyenthiyen2692-bit/yoga-yensac-brand) instead of full `design-os-brand`; optional `DESIGN_OS_SVG_ANIMATION` override; `cd docs/workflows/vendor/svg-capture && npm install` |
| **6** | Technical gates | `motion-rehearsal.mjs`, `av-gates.sh`, `check_contrast.py`, `export_sample_60fps.mjs`, `extract_clip_sequences.sh`, `run-motion-rehearsal.sh` | `run-motion-rehearsal.sh` prefers in-repo `motion-rehearsal.mjs`, else private `jang-skills` `es-motion-rehearsal`; **PRO verifier** = human/agent review (`maker != verifier`) |

## Python workflow deps

```bash
pip install -r docs/workflows/requirements-workflow.txt
# or: docs/workflows/scripts/py.sh <script.py> ...
```

- **Pillow** — `check_contrast.py`, `av-gates.sh` frame bookends  
- **numpy** — `mix_master_fixed.py`, `check_contrast.py`

## Upstream substitutes

When **`jang-skills`** is unavailable, this repo vendors minimal replacements for `music-grid.py`, `av-gates.sh`, **seek-capture** (`docs/workflows/vendor/svg-capture/`), and **motion-rehearsal** (`docs/workflows/scripts/motion-rehearsal.mjs`). Verify BPM on the **full-length** music WAV before cutting a 15s slice.

## External repo setup (automation)

```bash
bash docs/workflows/scripts/setup-design-os-repos.sh
# PRODUCTS_DIR overrides clone root (default: <repo>/.vendor)
```

Pins: `docs/workflows/external-repos.lock.json`. Does **not** commit clones (`.vendor/` is gitignored).

## Related repos (Project Yoga Clip)

| Repo | Role |
| --- | --- |
| [yoga-yensac-clips](https://github.com/nguyenthiyen2692-bit/yoga-yensac-clips) | Workflow, scripts, `examples/cvg-03`, `media/` |
| [yoga-yensac-brand](https://github.com/nguyenthiyen2692-bit/yoga-yensac-brand) | Tokens / Quạt Giấy |
| [yoga-mantra](https://github.com/nguyenthiyen2692-bit/yoga-mantra) | OPC / lint rules reference |