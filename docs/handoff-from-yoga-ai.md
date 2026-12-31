# Bàn giao: Project **Yoga Clip** (tách khỏi Yoga AI)

**Ngày:** 30/12/2026 (Asia/Saigon)  
**Từ:** Project Yoga AI (Library `bc-c9bc95b2-8c6c-4ca0-83bf-7fd056967d65`)  
**Tới:** Project **Yoga Clip** (Owner đã tạo trên Cursor)

---

## 1. Mục đích Project Yoga Clip

- Dựng clip Heartbeat (CVG series), workflow **G0–G10**, `maker != verifier`.
- Repo chính: **clips**; brand: **tokens/logo**; mantra: **đọc** giọng OPC / link knowledge (không duplicate pack).

---

## 2. Ba repo (SHAs tham chiếu 31/12/2026)

| Repo | URL | `main` | Vai trò trong Project Clip |
| --- | --- | --- | --- |
| **yoga-yensac-clips** | https://github.com/nguyenthiyen2692-bit/yoga-yensac-clips | _(see `film-tool-inventory.md`)_ | **Environment mặc định** — workflow, vendored `docs/workflows/scripts/`, `examples/cvg-03`, `media/` |
| **yoga-yensac-brand** | https://github.com/nguyenthiyen2692-bit/yoga-yensac-brand | `c127034` | Token Quạt Giấy, `symbol.svg`, `brand.json` |
| **yoga-mantra** | https://github.com/nguyenthiyen2692-bit/yoga-mantra | `b93640c` | OPC, Knowledge Pack — tham chiếu lint giọng, **không** sửa trừ khi task OPC |

Chi tiết: [`REPO-LAYOUT.md`](REPO-LAYOUT.md) · bản đầy đủ trên mantra: [`handoff-yoga-clip-project.md`](https://github.com/nguyenthiyen2692-bit/yoga-mantra/blob/main/docs/handoff-yoga-clip-project.md)

---

## 3. Environment Grok Build (gợi ý setup)

1. **Cloud environment** gắn repo: `https://github.com/nguyenthiyen2692-bit/yoga-yensac-clips`
2. **Request access** thêm: `yoga-yensac-brand` (đồ họa), tuỳ chọn `yoga-mantra` (đọc `IDENTITY.md`, `lint-copy`)
3. Đọc trước khi clip mới:  
   `docs/workflows/HUONG-DAN-DUNG-PHIM-TU-SO-0.md` · `docs/workflows/film-tool-inventory.md`

### Tools (G0–G1)

- Lọc ngôn VO tiếng Việt (trong repo, không cần `jang-skills`):  
  `python3 docs/workflows/scripts/vo-vietnamese-gate.py --file docs/workflows/examples/cvg-03/vo/script.md`

---

## 4. Việc đang mở (chuyển sang Yoga Clip)

| Việc | Trạng thái | Ghi chú |
| --- | --- | --- |
| **CVG-03** MP4 15s | Trên `clips` `main` | Owner duyệt / chốt hoặc ghi 3 ý sửa |
| Clip tiếp theo (B3 / A7 / …) | Chưa chọn | Bắt từ `clip-ngan` trên **clips** repo |
| Brand/clips **public** | Cảnh báo | Đổi **private** trên GitHub nếu theo OPSEC mantra |
| Phase 3 | Chưa | CI `lint-copy` trên clips; tag `cvg-03-v1` |

**Không làm trên Project Yoga AI:** render MP4, `gflow`, mix VO, sửa `examples/cvg-03/`.

---

## 5. Việc giữ trên Project Yoga AI

- 3 Knowledge Pack, freeze / Owner duyệt pack
- `IDENTITY`, `ROLES`, `COORDINATION`, Q30 câu chuyện
- Pack #1–#3 ingest, giáo án intake
- Tracker OPC (trừ CVG — xem §6)

---

## 6. Tracker Yoga AI (sau bàn giao)

- Task **Kịch bản CVG-03 điện thoại** → chuyển theo dõi sang Project **Yoga Clip** (hoặc đánh dấu *canceled* trên AI, tạo task mới trên Clip).
- Task tách repo / đồng bộ Library → **done** trên AI.

---

## 7. Tin nhắn mở đầu (copy vào chat Project Yoga Clip)

```text
Đây là Project Yoga Clip (YênSắc). Repo chính: github.com/nguyenthiyen2692-bit/yoga-yensac-clips (main).
Đọc docs/workflows/HUONG-DAN-DUNG-PHIM-TU-SO-0.md và handoff từ Yoga AI nếu có trong repo/store.
Việc hiện tại: duyệt clip-cvg-thoi-quen-03.mp4; chuẩn bị CVG tiếp theo theo cổng G0–G1.
Brand: yoga-yensac-brand. OPC tham chiếu: yoga-mantra (private).
```

---

## 8. Copy sang Library Project Yoga Clip (tuỳ chọn)

- Import hoặc paste link: bản `REPO-LAYOUT.md` + §7 ở trên.
- Không cần copy full `knowledge/` — chỉ URL mantra khi cần claim.

---

*Owner: lich k · Yoga Đúng Biên Độ · Thảm Tập An Tâm*