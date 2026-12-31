# Quy Trình Dựng Phim Từ Số 0 → MP4 Chuẩn Phát Hành (`DESIGN:OS × OPC`)

> **Dành cho:** Owner Nguyễn Thị Yến (và AI đồng hành trong Antigravity / Claude Code / Cursor)  
> **Mục tiêu:** Đóng gói trọn bộ quy trình sản xuất clip giáo dục thói quen dọc (`1080×1920`, `60fps`, Voice Over tiếng Việt tự nhiên + nhạc nền Yoga + đồ họa thương hiệu **Phương án 01 Quạt Giấy**) để Yến có thể **cài đủ công cụ từ đầu, tự dựng hoặc điều phối AI dựng clip mới**, mà vẫn giữ nguyên kỷ luật kiểm chứng `maker != verifier` và `0%` bán hàng tuần đầu.  
> **Ví dụ mẫu chạy thật đi kèm:** [`media/clip-cvg-thoi-quen-03.mp4`](../../../media/clip-cvg-thoi-quen-03.mp4) (`CVG-03 · 15.000s`) và toàn bộ mã nguồn tại [`examples/cvg-03/`](examples/cvg-03/README.md).

---

## Mục lục nhanh

1. [Tổng quan kiến trúc 6 tầng](#1-tổng-quan-kiến-trúc-6-tầng)
2. [Cài đặt toàn bộ Dependencies từ số 0](#2-cài-đặt-toàn-bộ-dependencies-từ-số-0)
3. [Quy trình 6 bước chuẩn (G0–G10 & 3 Cổng Duyệt Owner)](#3-quy-trình-6-bước-chuẩn-g0g10--3-cổng-duyệt-owner)
4. [Chuẩn thiết kế chữ Kinetic & bảng màu trên phim](#4-chuẩn-thiết-kế-chữ-kinetic--bảng-màu-trên-phim)
5. [Tự tái lập / chỉnh sửa clip mẫu CVG-03](#5-tự-tái-lập--chỉnh-sửa-clip-mẫu-cvg-03)
6. [Sự cố thực tế hay gặp & cách xử lý đã kiểm chứng](#6-sự-cố-thực-tế-hay-gặp--cách-xử-lý-đã-kiểm-chứng)

---

## 1. Tổng quan kiến trúc 6 tầng

Khác với cách ghép ảnh đơn giản hay để AI tự vẽ hộp/nhãn tràn màn hình, quy trình này khóa **âm thanh làm đồng hồ chủ (`Audio-is-Clock`)** và tách rạch ròi 6 tầng công cụ:

```text
1. Ngôn từ & Ranh giới OPC (yoga-mantra + design-os-vietnamese)
   └── Khóa kịch bản, lọc từ cấm & claim y khoa (lint-copy.py, vo-vietnamese-gate.py)
         │
2. Nhạc Yoga & Nhịp cắt Bar Grid (flowmusic-cli + music-grid.py)
   └── Sinh nhạc không lời (Lyria 4), giải mã bằng ffmpeg 48kHz, khóa mốc cắt theo bar nhạc
         │
3. Voice Over tiếng Việt & Mix tuyến tính (ElevenLabs eleven_v4 + mix_master_fixed.py)
   └── Lời thoại ngắn khớp từng nhịp, duck nhạc, chuẩn -14 ± 0.5 LUFS (linear loudnorm)
         │
4. Keyframe & Video chuyển động người thật (gflow-cli: Nano Banana + Veo 3.1 Lite)
   └── Khóa tạo hình nhân vật nhất quán, gen 9:16, cắt chính xác cửa sổ cử động đẹp
         │
5. Design System & Sân khấu Motion 60fps (design-os CLI + design-os-brand + design-os-svg-animation)
   └── Token Phương án 01 Quạt Giấy, Kinetic Type SF Pro Display / Inter, scrim gradient dưới lên
         │
6. Bộ Gate Kỹ thuật & Kiểm chứng Độc lập (motion-rehearsal + av-gates + PRO Verifier)
   └── Kiểm nhảy glyph, tràn khung, Rec.709 BT.709, tương phản pixel >= 4.5:1, maker != verifier
```

| Khi nào dùng gì? | Công cụ chính |
|---|---|
| Rà kịch bản, loại văn phong gượng / chẩn đoán | `yoga-mantra/scripts/lint-copy.py` + `design-os-vietnamese` (`vi-validate-copy`) |
| Sinh nhạc nền Yoga êm dịu & lấy lưới nhịp | `flowmusic-cli` (`flowmusic`) + `docs/workflows/scripts/music-grid.py` |
| Sinh giọng đọc Miền Nam tự nhiên không kịch | `docs/workflows/scripts/tts-elevenlabs.sh` (`eleven_v4`) + `mix_master_fixed.py` |
| Tạo nhân vật đồng nhất, ảnh đầu & clip Veo | `gflow-cli` (`gflow`) |
| Kiểm tra HTML stage (layout, a11y, taste, axe) | `design-os` CLI (`ease-design`) · `design-os audit <file.html> --json` |
| Nguồn token màu, logo `Quạt Giấy`, quy tắc `one-red` | `design-os-brand` + `docs/drafts/brand-options-261224/option-1-quat-giay/` |
| Chạy sân khấu 60fps, spring physics & render 900 frames | Vendored `docs/workflows/vendor/svg-capture/` (`seek-capture.mjs`) + `hyperframes-motion-presets.mjs`; full checkout qua `setup-design-os-repos.sh` |
| Bắt lỗi nhảy chữ 1 frame, tràn chữ, kiểm audio/pixel | `run-motion-rehearsal.sh --strict`, `av-gates.sh`, `check_contrast.py` (under `docs/workflows/scripts/`) |

---

## 2. Cài đặt toàn bộ Dependencies từ số 0

Hướng dẫn cho **macOS (Apple Silicon)** — khuyến nghị giữ chung mọi kho công cụ dưới `$HOME/Products/`.

### 2.1. Công cụ nền hệ thống (`Homebrew` + `uv` + `Chrome`)

```sh
# 1. Cài Homebrew Tools: Python 3.12, Node (>= 20), FFmpeg/FFprobe, librsvg, uv
brew install python@3.12 node ffmpeg librsvg uv

# 2. Cài Google Chrome (bắt buộc cho headless capture 60fps & motion-rehearsal)
brew install --cask google-chrome

# 3. Kiểm tra nhanh phiên bản
node --version      # >= v20
ffmpeg -version
ffprobe -version
uv --version
```

### 2.2. Cài `gflow-cli` (tạo ảnh Nano Banana / Nano3 & video Veo 3.1)

```sh
# Cài qua uv kèm PIL/pillow và extras TTS từ GitHub chính thức
uv tool install --from "git+https://github.com/ffroliva/gflow-cli" "gflow-cli[tts]" --with pillow

# Cài trình duyệt Chromium nội bộ cho Playwright của gflow
~/.local/share/uv/tools/gflow-cli/bin/playwright install chromium

# Đăng nhập tài khoản Google Flow một lần (mở trình duyệt lưu session an toàn ngoài Git)
gflow auth login
gflow --help
```

> **Lưu ý TTS Việt:** Tùy chọn `edge-tts` đôi khi bị chặn HTTP 403 trên một số mạng; giọng đọc mẫu của `CVG-03` dùng **ElevenLabs (`eleven_v4`)** với API key đặt tại `~/.config/elevenlabs/.env` (giữ tuyệt đối ngoài Git).

### 2.3. Cài `flowmusic-cli` (tạo nhạc nền Yoga bằng Lyria 4)

```sh
uv tool install "flowmusic-cli[game]"

# Đăng nhập & kiểm tra credit
flowmusic auth login
flowmusic credits
```

### 2.4. Capture vendored + clone DESIGN:OS repos (pin theo lock)

Clip CVG **không** cần clone cả repo `design-os-svg-animation` (~200MB+) chỉ để xuất 60fps: bundle tối thiểu nằm tại `docs/workflows/vendor/svg-capture/` (xem README trong thư mục đó).

```sh
# Chạy từ thư mục gốc yoga-yensac-clips
cd docs/workflows/vendor/svg-capture && npm install && cd ../../..

# Khi cần design-os CLI, brand kernel, motion IR đầy đủ — clone theo commit đã khóa:
bash docs/workflows/scripts/setup-design-os-repos.sh
# PRODUCTS_DIR="$HOME/Products" bash docs/workflows/scripts/setup-design-os-repos.sh   # tuỳ chọn

# Chỉ cần token Quạt Giấy (symbol/seal/one-red) cho clip: dùng yoga-yensac-brand thay full design-os-brand
```

Commit pin: [`external-repos.lock.json`](external-repos.lock.json).

### 2.5. Cài `design-os` CLI & kernel `ui` (`ease-design`)

Sau khi `setup-design-os-repos.sh` đã clone `design-os` vào `$PRODUCTS_DIR/design-os` (hoặc `$HOME/Products`):

```sh
npm install -g ease-design
cd "${PRODUCTS_DIR:-$HOME/.vendor}/design-os/design-os"
uv tool install -e .
design-os doctor
```

### 2.6. Motion engine đầy đủ & `design-os-brand` (tuỳ chọn)

```sh
# Full motion checkout (skills, promo, Anti-Flop gates) — chỉ khi cần vượt CVG export tối thiểu
cd "${PRODUCTS_DIR:-$HOME/.vendor}/design-os-svg-animation"
npm install
npm test

# Full brand kernel in/ảo — hoặc yoga-yensac-brand cho clip Quạt Giấy
cd "${PRODUCTS_DIR:-$HOME/.vendor}/design-os-brand"
python3 -m venv .venv && source .venv/bin/activate
pip install -e .
```

> **Cổng dev mặc định:** `local-server-config.mjs` (vendored) dùng cổng **`127.0.0.1:4323`**.

*(Chi tiết trọn bộ 15 bước in ấn/brand xem thêm tại [`docs/drafts/brand-options-261224/HUONG-DAN-TU-DAU-DEN-CUOI.md`](../../drafts/brand-options-261224/HUONG-DAN-TU-DAU-DEN-CUOI.md)).*

### 2.7. Cài `design-os-vietnamese` (Kiểm định ngôn ngữ Việt & bao phủ dấu Font)

```sh
cd "$HOME/Products"
git clone https://github.com/jangtrinh/design-os-vietnamese.git
cd design-os-vietnamese
python3 -m venv .venv
source .venv/bin/activate
pip install -e .

# Các lệnh sẵn dùng sau khi kích hoạt venv:
vi-validate-copy --help
vi-font-coverage --help
```

### 2.8. Bộ kỹ năng AI (`es-designer` · `es-product-film` · `es-motion-rehearsal` · `product-designer`)

Nếu Yến chạy quy trình bằng AI agent (**Antigravity / Claude Code**), phân bố đúng nguồn của 2 kho skill như sau:
- **`es-designer`** nằm tại `design-os-skills` (`https://github.com/jangtrinh/design-os-skills.git`).
- **`es-product-film`** và **`product-designer`** vẫn có thể đồng bộ từ `jang-skills` nội bộ. **`motion-rehearsal`** mặc định dùng [`scripts/motion-rehearsal.mjs`](scripts/motion-rehearsal.mjs) trong repo này; wrapper [`run-motion-rehearsal.sh`](scripts/run-motion-rehearsal.sh) chỉ fallback lên `jang-skills` khi file in-repo thiếu.

```sh
cd "$HOME/Products"
git clone https://github.com/jangtrinh/design-os-skills.git
# Nếu tài khoản GitHub có quyền truy cập kho skill nội bộ:
git clone https://github.com/jangtrinh/jang-skills.git
```

Các script cho mẫu CVG-03 (`mix_master_fixed.py`, `vo-vietnamese-gate.py`, `music-grid.py`, `tts-elevenlabs.sh`, `vo-trim.sh`, `vo-fit-check.py`, `av-gates.sh`, `run-motion-rehearsal.sh`, `extract_clip_sequences.sh`, `export_sample_60fps.mjs`, `check_contrast.py`) nằm trong [`scripts/`](scripts/). Bảng tier & công cụ ngoài repo: [`film-tool-inventory.md`](film-tool-inventory.md). File mẫu `bounds.json`: [`examples/cvg-03/evidence/bounds.json`](examples/cvg-03/evidence/bounds.json).

---

## 3. Quy trình 6 bước chuẩn (`G0–G10` & 3 Cổng Duyệt Owner)

### Bước 1 (`G0–G1`) — Chốt Kịch Bản, Tách Beats & Khóa Ngôn Từ (`Cổng duyệt 1`)

1. Lấy thói quen từ `docs/clip-ngan-thoi-quen-tu-the-xau.md` (hoặc kịch bản chi tiết).
2. Cắt nhỏ mỗi câu on-screen tối đa 3–5 từ ngắn gọn cho Kinetic Type (không chép nguyên câu dài của VO lên màn hình).
3. Giữ nguyên **ranh giới OPC**: `0%` lời bán hàng trong tuần 1–3; không chẩn đoán, không hứa hết đau; câu khuyến cáo an toàn chuẩn: *"Đau dữ dội, tê tay chân hoặc chóng mặt — nên đi khám."*
4. Chạy bộ gate ngôn ngữ trước khi chạm TTS:
   ```sh
   python3 scripts/lint-copy.py .
   python3 docs/workflows/scripts/vo-vietnamese-gate.py --file docs/workflows/examples/cvg-03/vo/script.md
   ```
   > Tuỳ chọn (khi đã đồng bộ `jang-skills` vào `~/.gemini/config/skills/`): có thể dùng bản upstream `es-product-film/scripts/vo-vietnamese-gate.py` thay cho bản trong repo.
5. **[DỪNG CHỜ DUYỆT — Checkpoint 1]:** Owner duyệt chữ on-screen + kịch bản lời đọc trước khi thu giọng.

### Bước 2 (`G2`) — Nhạc Nền Yoga, Lưới Bar Grid & Audio Master (`Cổng duyệt 2`)

1. Tạo nhạc không lời êm dịu (`flowmusic generate`) và tải bản `.wav` / `.mp3`, sau đó giải mã bằng **`ffmpeg`** sang `48 kHz stereo WAV` (không dùng `afconvert` vì lệch ~`12 ms`).
2. Đo BPM & lưới bar để chốt trước thời điểm cắt cảnh (`cuts.json`):
   ```sh
   bash docs/workflows/scripts/py.sh docs/workflows/scripts/music-grid.py \
     audio/music-full-48k.wav --out audio/grid-full.json --fps 60
   ```
   > **Mẹo thực tế:** Đo `music-grid.py` trên bản track đầy đủ (`>= 30s`) trước khi cắt lát `15s` — cắt lát ngắn `15s` trước dễ bị lệch nhịp ước lượng (`129.58 BPM` giả so với `121.91 BPM` gốc).
3. Thu Voice Over bằng ElevenLabs (`eleven_v4`, ổn định cảm xúc vừa phải `stab 0.75`, `sim 0.85`, `style 0.15`, **không** viết HOA để nhấn âm, **không** dùng thẻ tag cảm xúc).
4. Cắt khoảng lặng hai đầu (`docs/workflows/scripts/vo-trim.sh`), đặt mốc bắt đầu sớm nhẹ hoặc khớp từng ô bar nhạc (`vo-timing.json`), chạy `docs/workflows/scripts/vo-fit-check.py --words` kiểm xem âm cuối kết thúc gọn **trước** điểm cắt Beat 4 ít nhất `100 ms`.
5. Mix tuyến tính bằng [`scripts/mix_master_fixed.py`](scripts/mix_master_fixed.py):
   ```sh
   uv run --with numpy python3 docs/workflows/scripts/mix_master_fixed.py \
     --music audio/music-15s-master.wav \
     --timing vo/vo-timing-v1.json \
     --takes vo/takes \
     --out out/audio-master.wav \
     --duration 15.0 --music-gain 0.42 --vo-gain-db 3.5 --vo-ceil-db -4.5
   ```
   Đảm bảo kết quả in ra **`normalization_type: linear`**, `I` nằm trong `-14 ± 0.5 LUFS`, `TP <= -1.5 dBTP`, và nhạc nền Beat 4 End Card vang êm đến `14.20s` rồi dịu tắt về im lặng trước `15.00s`.
6. **[DỪNG CHỜ DUYỆT — Checkpoint 2]:** Gửi Owner nghe file preview VO + nhạc + ảnh `beat-grid-15s.png` trước khi render hình động.

### Bước 3 (`G3–G7`) — Keyframe Đồng Nhất & Video Veo I2V (`gflow-cli`)

1. Khóa tạo hình nhân vật bằng 1 ảnh gốc (`char-ref`), sinh **Keyframe đầu clip** (Beat 1) và **Keyframe tư thế đúng** (Beat 3) ở tỉ lệ dọc `9:16` bằng Nano Banana (`gflow image generate --aspect 9:16`).
2. Từ từng ảnh keyframe đã duyệt bằng mắt, chạy Veo I2V (`clip1-hook.mp4`, `clip2-fix.mp4`).
   ```sh
   # Cú pháp chạy ổn định đi qua route=direct (tránh selector drift UI upload):
   gflow video i2v \
     --initial-frame path/to/keyframe.jpg \
     --model veo-lite \
     --aspect 9:16 \
     "Prompt mô tả chuyển động nhỏ tự nhiên..."
   ```
3. Xem kiểm tra cả `8s` video Veo để cắt bỏ mọi phần biến dạng cuối clip (ví dụ trên `clip2-fix.mp4`, giây thứ 4 nhân vật nhắm mắt ngửa cằm -> chỉ lấy cửa sổ `0.00s -> 2.75s` làm `66` khung và làm mượt bằng nội suy sub-frame canvas).
4. Giải nén chuỗi JPEG chất lượng cao `1080×1920` qua [`scripts/extract_clip_sequences.sh`](scripts/extract_clip_sequences.sh) — giúp sân khấu seek từng frame chính xác tuyệt đối `1/60s` không lệch giải mã H.264.

### Bước 4 (`G8`) — Dựng Sân Khấu 60fps & Tinh Giản Chữ (`es:designer` + `Quạt Giấy`)

1. Tạo trang sân khấu có đồng hồ ảo `window.__seekToTime(t)` và `window.__readyPromise` theo chuẩn `design-os-svg-animation`.
2. **Tinh giản AI slop (theo Red Team):**
   - **Không** bọc card bo góc, **không** dùng viền mờ, **không** tạo pill badge nhãn thừa, **không** vẽ thanh progress bar trang trí, **không** dùng raw emoji.
   - Đặt **SF Pro Display** cỡ lớn (`108–122px`, font stack `-apple-system, BlinkMacSystemFont, 'SF Pro Display', 'Inter', sans-serif`) trên một lớp **gradient scrim mỏng từ dưới lên** (`linear-gradient(to top, rgba(28,35,43,0.84) ... 0.00)`).
   - Xử lý dấu tiếng Việt bằng `.normalize('NFC')`, tách cụm ký tự bằng `new Intl.Segmenter('vi', { granularity: 'grapheme' })` và nới `clipPath` (`top: -0.34em`, `bottom: -0.28em`) để không bao giờ xén mất mũ chữ hoa hoặc dấu nặng.
   - Với đồng hồ góc `00° → 45°`, giữ cố định **2 chữ số tabular (`font-variant-numeric: tabular-nums`)** để ký hiệu `°` không nhảy ngang 1 frame khi chuyển từ `9°` sang `10°`.
   - Tuân thủ quy tắc **`one-red` (`brand.json`)**: sắc đỏ son `#c8402b` chỉ xuất hiện duy nhất trên **kẹp đỏ** của đồ họa Quạt Giấy (Beat 2) và **triện `YĐ`** trên `symbol.svg` ở End Card (Beat 4).
   - **Khung đầu (`Frame 0`)** luôn phủ phẳng một màu nền (`YMIN = YMAX = 230`); **khung cuối (`Frame 899`)** tắt đen chuẩn TV (`Y=16`).

### Bước 5 (`G9–G10`) — Chạy Toàn Bộ Gate & Kiểm Định Độc Lập (`PRO Verifier`)

```sh
# 1. Kiểm tra DOM / Layout / Taste / A11y / Axe
design-os audit path/to/stage.html --json

# 2. Kiểm motion từng frame bằng headless Playwright (--strict: 0 findings, 0 gaps)
bash docs/workflows/scripts/run-motion-rehearsal.sh \
  "http://127.0.0.1:4323/stage/yoga-cvg03.html?t=0.10&autoplay=true" \
  --select "#video-stage" --out /tmp/mr-beat1 --ms 3600 --every 300 --settle 100 --width 1080 --height 1920 --strict

# 3. Xuất 900 khung hình 60/1 fps chuẩn Rec.709 (yuv420p, range=tv) + ghép audio-master
node docs/workflows/scripts/export_sample_60fps.mjs \
  out/clip-final.mp4 out/audio-master.wav

# 4. Kiểm gate container, FPS, loudness, frame đầu phẳng & frame cuối đen
bash docs/workflows/scripts/av-gates.sh \
  out/clip-final.mp4 --duration 15.0 --fps 60 --lufs -14 --lufs-tol 0.5 --tp -1.5 --size 1080x1920

# 5. Đo độ tương phản WCAG thực tế trực tiếp trên từng pixel ảnh giải mã từ .mp4 (bắt buộc >= 4.5:1)
# Yêu cầu có file bounds.json (mẫu sẵn ở examples/cvg-03/evidence/bounds.json) trong thư mục ảnh hoặc truyền ở tham số 2
bash docs/workflows/scripts/py.sh \
  docs/workflows/scripts/check_contrast.py path/to/decoded-stills-dir examples/cvg-03/evidence/bounds.json
```

> **Kỷ luật bắt buộc (`maker != verifier`):** Sau khi tự kiểm, luôn giao toàn bộ `.mp4` + khung giải mã cho agent dùng model **`PRO`** đọc/xem độc lập trước khi trình **[DỪNG CHỜ DUYỆT — Checkpoint 3]** cho Owner duyệt. Không tự tuyên bố đạt nếu bất kỳ gate nào vẫn đỏ.

### Bước 6 — Cập nhật Tài liệu, Hồ sơ `facts.json` & Tạo PR

- Lưu đầy đủ hồ sơ truy xuất nguồn tại `facts.json` (ghi rõ công cụ AI sinh từng lớp hình/âm thanh, ngưỡng cắt, disclaimer).
- Chạy `python3 scripts/lint-copy.py .` phải đạt `0` vi phạm; không commit file `.env`, cookie, khóa API hay đường dẫn máy cá nhân (luôn dùng `~/` hoặc `$HOME/`).

---

## 4. Chuẩn thiết kế chữ Kinetic & bảng màu trên phim

Áp dụng đồng nhất với **Phương án 01 — Quạt Giấy** (`docs/drafts/brand-options-261224/option-1-quat-giay/brand.json`):

| Vai trò | Mã màu | Quy tắc dùng trên phim |
| --- | --- | --- |
| Giấy ấm nền / Chữ trắng | `#fbf8f2` | Nền Beat 2 & Beat 4; chữ trắng Beat 1 & Beat 3 trên gradient scrim |
| Mực tối | `#1c232b` | Chữ Beat 2 & Beat 4, viền nan quạt, tâm xoay; làm màu gốc gradient scrim (`rgba(28,35,43,α)`) |
| Xanh sương / Xám xanh nhạt | `#b9cfc6` / `#cfdfd8` | Cánh quạt biên độ an toàn sớm (`0° → 30°`) & vòng rạng nhẹ nền End Card |
| Đào phấn | `#f1cfc5` | Cánh quạt vùng chuyển độ gập sâu (`30° → 45°`) |
| **Một chấm đỏ (`one-red`)** | **`#c8402b`** | **Chỉ dùng ở kẹp đỏ Beat 2 và triện `YĐ` trên `symbol.svg`.** Cấm đặt lên chữ, nút hay viền phụ |

---

## 5. Tự tái lập / chỉnh sửa clip mẫu `CVG-03`

Xem chi tiết lệnh chạy lại từng bước tại [`examples/cvg-03/README.md`](examples/cvg-03/README.md):
1. Đổi lời chữ on-screen -> sửa phần `initWords()` trong `examples/cvg-03/stage/yoga-cvg03-engine.js` và đồng bộ `examples/cvg-03/vo/script.md`.
2. Đổi timing lời đọc theo nhạc mới -> sửa `examples/cvg-03/vo/vo-timing-v1.json`, chạy lại `scripts/mix_master_fixed.py`.
3. Render lại qua `scripts/export_sample_60fps.mjs` rồi chạy đủ 3 gate (`motion-rehearsal --strict`, `av-gates.sh`, `check_contrast.py`).

---

## 6. Sự cố thực tế hay gặp & cách xử lý đã kiểm chứng

1. **Lỗi `UiSelectorDriftError` (`'upload'`) khi chạy `gflow video i2v`:**  
   Khi giao diện `flow.google.com` đổi tên nút tải ảnh, truyền đường dẫn ảnh cục bộ qua `--initial-frame`, đặt `--model veo-lite --aspect 9:16` và **bỏ qua** cờ `--duration` / `--resolution` để đi đường `Route.DIRECT` (`direct_http`).
2. **Lỗi âm thanh cúp im lặng ở cuối video khi chạy `sidechaincompress` trong FFmpeg:**  
   `mix-master.py` gốc truyền thẳng bus `[vo]` (kết thúc ở `11.71s`) vào `sidechaincompress`, khiến luồng nhạc nền bị ngừng cùng lúc khi VO kết thúc dù còn Beat 4 End Card (`11.81s–15.00s`). Giải pháp đã vá trong `scripts/mix_master_fixed.py`: **đệm im lặng `apad=whole_dur=15.0,atrim=end_sample=720000` lên `[vo]` trước khi `asplit=2[vo][sc]`**.
3. **Chuyển `yuvj420p` (full-range từ Chrome JPEG) sang `bt709` (`tv`) để không sai màu trên iOS/Reels/TikTok:**  
   Khi đóng gói `ffmpeg` từ đầu ra Chrome headless, luôn truyền cả bộ filter `scale=in_range=pc:out_range=tv,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,format=yuv420p` và `-x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709`.
4. **Hàng chữ trên đầu dòng Beat 1 rơi khỏi vùng tối gradient (`CR < 4.5:1`):**  
   Áo sơ mi xanh nhạt hoặc cửa sổ sáng dễ đẩy luminance nền lên cao. Luôn kéo chiều cao scrim gradient lên ~`980px` với điểm dừng đậm `0.74–0.84` phía sau chữ và xác nhận trực tiếp trên `.mp4` giải mã bằng `scripts/check_contrast.py` đạt tối thiểu `>= 4.5:1`.
5. **Báo giả `edge-slice` từ `frame-gates.py` trên cảnh video thật tràn viền:**  
   `frame-gates.py` đọc các pixel tương phản ở cạnh ảnh full-bleed (nếp ghế sofa, rèm cửa) thành cạnh chữ bị cắt. Khi thấy `edge-slice` trên cảnh quay người thật tràn khung, mở khung hình kiểm tra trực tiếp bằng mắt trước khi sửa code.
6. **Không phân phối font hệ thống Apple (`SFNS.ttf`) vào repo:**  
   CSS ưu tiên `'SF Pro Display'` qua `-apple-system, BlinkMacSystemFont` khi mở trên macOS (như máy build chính), đồng thời khai báo sẵn fallback `InterVariable.woff2` (giấy phép mở OFL) để Linux/Windows hoặc trình duyệt không có SF Pro vẫn hiển thị đầy đủ dấu tiếng Việt mượt mà.
