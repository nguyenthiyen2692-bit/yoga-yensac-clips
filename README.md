# YênSắc — Clip AI & Dựng phim (CVG / 60fps)

Kịch bản clip, storyboard, workflow dựng phim từ số 0, ví dụ `cvg-03`, và toàn bộ media clip hiện có.

## Liên kết

| Repo | Vai trò |
|------|---------|
| [yoga-mantra](https://github.com/nguyenthiyen2692-bit/yoga-mantra) | OPC / hiến chương, knowledge packs |
| [yoga-yensac-brand](https://github.com/nguyenthiyen2692-bit/yoga-yensac-brand) | Brand canonical (symbol, seal, tokens) |

## Cây thư mục chính

```text
docs/workflows/                   # HUONG-DAN, film-tool-inventory, scripts/, vendor/svg-capture, examples/cvg-03
docs/clip-*.md                    # Kịch bản & storyboard CVG / series thói quen
docs/owner-media-inventory.md
media/                            # MP4/PNG clip & stills
scripts/lint-copy.py              # Lint copy cục bộ (tuỳ chọn)
rules/banned-terms.yaml
```

## Workflow (G0–G1)

Hướng dẫn: `docs/workflows/HUONG-DAN-DUNG-PHIM-TU-SO-0.md` — inventory: `docs/workflows/film-tool-inventory.md` — 60fps capture vendored: `docs/workflows/vendor/svg-capture/` — clone DESIGN:OS: `bash docs/workflows/scripts/setup-design-os-repos.sh` — gate VO: `python3 docs/workflows/scripts/vo-vietnamese-gate.py --file docs/workflows/examples/cvg-03/vo/script.md`

## Lint copy (tuỳ chọn)

```bash
python3 scripts/lint-copy.py .
```

## Nguồn import

Phase 1: sao chép từ [`yoga-mantra`](https://github.com/nguyenthiyen2692-bit/yoga-mantra) @ `21bfda4e8d2c8d4480677be848e1d351fa1a320e`.

Không commit `.env` hay secrets; ElevenLabs và API keys giữ ngoài Git.