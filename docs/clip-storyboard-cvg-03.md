# Storyboard CVG-03 — B1+: Cúi cổ xem điện thoại (`15.0s` · `60fps` · VO + Nhạc Yoga)

> **Trạng thái:** Beat 3 picture rebuilt. Owner Checkpoint 3 is still open. Do not treat this note as Owner approval.
> **Kịch bản:** [`clip-kich-ban-cvg-03.md`](clip-kich-ban-cvg-03.md) (`15.000s` · 4 Beat khớp bar nhạc `121.91 BPM`)  
> **Video thành phẩm:** [`media/clip-cvg-thoi-quen-03.mp4`](../media/clip-cvg-thoi-quen-03.mp4) (`1080×1920`, `60/1 fps`, Rec.709 `bt709`, `-13.5 LUFS`)  
> **Mã nguồn & tài liệu tự dựng:** [`docs/workflows/film-production/`](workflows/film-production/HUONG-DAN-DUNG-PHIM-TU-SO-0.md)

| Mục | Giá trị |
| --- | --- |
| Mã | CVG-03 |
| Độ dài | **`15.000 giây`** (`900` khung hình, `60fps`) |
| Bối cảnh | Ghế sofa ánh sáng tự nhiên ban ngày — **một người (`ChiAn`)**, nhìn điện thoại |
| Giọng đọc & Nhạc | ElevenLabs `Nhuận Nguyễn` (`eleven_v4`) + `Sunrise Stillness` (`flowmusic` Lyria 4, trộn sidechain tuyến tính `-13.5 LUFS`) |
| Thương hiệu | **Phương án 01 — Quạt Giấy** (`#fbf8f2`, `#1c232b`, `#b9cfc6`, `#f1cfc5`, quy tắc `one-red` `#c8402b`) |
| Quy trình tái lập | [`workflows/film-production/examples/cvg-03/README.md`](workflows/film-production/examples/cvg-03/README.md) |

---

## Khung duyệt giải mã trực tiếp từ MP4 (`1080×1920`)

### 0.00–3.94s · Beat 1 — Hook (`Màn hình / quá thấp?`)

**On-screen (`SF Pro Display` trên gradient scrim từ dưới lên):** *Màn hình / quá thấp?*  
**VO:** *"Chị có hay cúi gập cổ khi xem điện thoại không?"*

![Beat 1 Hook — cúi cổ xem điện thoại trên sofa](../media/clip-cvg-03-hook.png)

### 3.94–7.87s · Beat 2 — Quạt Giấy (`00° → 45° · Tăng tải gáy.`)

**On-screen:** Số đếm góc `00° → 45°` (`tabular-nums`), nan quạt giấy mở dần trên nền giấy ấm `#fbf8f2`, **chỉ 1 kẹp đỏ `#c8402b`** chốt ở đỉnh `45°`, chữ *Tăng tải gáy.*  
**VO:** *"Cúi đầu lâu, vùng cổ gáy thường dễ bị căng mỏi."*

![Beat 2 Quạt Giấy — 45 độ tăng tải gáy](../media/clip-cvg-03-fan.png)

### 7.87–11.81s · Beat 3 — Chỉnh nhẹ (`Nâng tầm mắt.` → `Thu nhẹ cằm.` → `Vai thả mềm.`)

**On-screen (đồng bộ từng vế giọng đọc):** *Nâng tầm mắt.* → *Thu nhẹ cằm.* → *Vai thả mềm.*  
**VO:** *"Chị nâng máy ngang mắt, thu nhẹ cằm, thở ra êm."*

![Beat 3 Chỉnh nhẹ — nâng máy ngang tầm mắt, thu nhẹ cằm](../media/clip-cvg-03-fix.png)

### 11.81–15.00s · Beat 4 — End Card & Nhạc dịu tắt (`14.20s–14.98s`)

**On-screen:** Logo vector *Quạt Giấy* + triện son `YĐ` (`symbol.svg`), *Yoga Đúng Biên Độ · Thảm Tập An Tâm · YênSắc*, khuyến cáo khám khi có cờ đỏ & ghi chú minh họa AI. Nhạc nền giữ mượt rồi dịu tắt sạch về khung đen cuối (`Y=16`).

![Beat 4 End Card — Yoga Đúng Biên Độ](../media/clip-cvg-03-end.png)

---

## Tổng quan 16 khung giải mã (`60fps` Export Proof)

![Contact sheet 16 khung CVG-03](../media/clip-cvg-03-storyboard-sheet.png)

---

## Checklist duyệt & Kiểm chứng kỹ thuật (`maker != verifier`)

- [x] Khóa kịch bản `VO` & tách nhịp bar nhạc (`0 / 3.937 / 7.875 / 11.812s`) — Checkpoint 1 & 2 đã chốt
- [x] Beat 1 vẫn dùng clip Veo `0.25..4.25s`. Beat 3 dùng still đã sửa, giữ `0.00..2.75s` rồi retimed trên sân khấu
- [x] Chữ Kinetic khóa giữ nguyên: `Nâng tầm mắt.` → `Thu nhẹ cằm.` → `Vai thả mềm.`
- [ ] `motion-rehearsal --strict` chưa chạy lại trên bản sửa Beat 3
- [x] Bản sửa đo lại: `15.000s`, `900` frames, `60/1 fps`, `yuv420p` `bt709` `tv`, `-13.5 LUFS`, `-2.0 dBTP`, Frame `0` Y=`230`, Frame `899` Y=`16`
- [x] Beat 3 rebuilt so `7.87–11.81s` holds open eyes, phone at eye level, and a light chin tuck
- [ ] Owner Nguyễn Thị Yến xem bản hoàn chỉnh [`clip-cvg-thoi-quen-03.mp4`](../media/clip-cvg-thoi-quen-03.mp4) — Checkpoint 3 chưa duyệt
