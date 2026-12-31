# CVG-03 — Ví dụ mẫu trọn vẹn (15s · 9:16 · 60fps · Voice Over + Nhạc nhẹ Yoga)

Thư mục này chứa toàn bộ mã nguồn sân khấu, assets gốc, file cắt VO, nhạc nền, cấu hình timing và bằng chứng kiểm định để Yến có thể **chạy lại từ nguồn tới file `.mp4` hoàn chỉnh** theo [`../../HUONG-DAN-DUNG-PHIM-TU-SO-0.md`](../../HUONG-DAN-DUNG-PHIM-TU-SO-0.md).

## Thành phẩm đã xuất & đóng dấu kiểm định độc lập

- Video thành phẩm: [`../../../../../media/clip-cvg-thoi-quen-03.mp4`](../../../../../media/clip-cvg-thoi-quen-03.mp4) (`15.000s · 1080×1920 · 60fps · -13.5 LUFS · BT.709`)
- Bảng 16 khung giải mã từ `.mp4`: [`../../../../../media/clip-cvg-03-storyboard-sheet.png`](../../../../../media/clip-cvg-03-storyboard-sheet.png)
- Hồ sơ đối soát nguồn sự thật: [`facts.json`](facts.json)
- Kịch bản & mốc thời gian bar nhạc: [`vo/script.md`](vo/script.md), [`vo/vo-timing-v1.json`](vo/vo-timing-v1.json), [`audio/cuts.json`](audio/cuts.json)

## Tái lập nhanh bản `clip-cvg-thoi-quen-03.mp4` trên máy

Yêu cầu đã cài `ffmpeg`, `ffprobe`, `uv`, `node` (≥ 20), Google Chrome, và `cd docs/workflows/vendor/svg-capture && npm install` (puppeteer-core cho export/motion-rehearsal).

```sh
# Chạy từ thư mục gốc repo yoga-yensac-clips
ROOT=docs/workflows
EX=docs/workflows/examples/cvg-03

# 1. Giải nén chuỗi frame 1080x1920 từ 2 clip Veo nguồn vào stage/media/seq/
bash "$ROOT/scripts/extract_clip_sequences.sh"

# 2. Trộn audio master tuyến tính (-14 +- 0.5 LUFS, giữ đuôi nhạc Beat 4 đến 15.0s)
uv run --with numpy python3 "$ROOT/scripts/mix_master_fixed.py" \
  --music "$EX/audio/music-15s-master.wav" \
  --timing "$EX/vo/vo-timing-v1.json" \
  --takes "$EX/vo/takes" \
  --out "$EX/out/audio-master.wav" \
  --duration 15.0 --music-gain 0.42 --vo-gain-db 3.5 --vo-ceil-db -4.5

# 3. Render 900 khung hình 60fps Rec.709 (tv) + ghép audio-master
node "$ROOT/scripts/export_sample_60fps.mjs" \
  "$EX/out/clip-cvg-thoi-quen-03.mp4" \
  "$EX/out/audio-master.wav" \
  "$EX"
```
