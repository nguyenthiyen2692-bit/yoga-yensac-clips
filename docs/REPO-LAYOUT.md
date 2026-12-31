# Ba repo GitHub (Yoga AI / OPC)

Project Library mirrors **`yoga-mantra`** (core). Brand assets và clip production live on dedicated repos — xem SHA dưới khi cần đối chiếu.

| Repo | URL | `main` SHA (2025-12-30) | Nội dung chính |
| --- | --- | --- | --- |
| **yoga-mantra** | https://github.com/nguyenthiyen2692-bit/yoga-mantra | `b93640c` | Hiến chương OPC, `docs/` vận hành, 3 Knowledge Packs `UKMC.v2`, linter |
| **yoga-yensac-brand** | https://github.com/nguyenthiyen2692-bit/yoga-yensac-brand | `c127034` | Brand *Quạt Giấy*, token/logo, playbook, `.agents/brand-context.md` đầy đủ |
| **yoga-yensac-clips** | https://github.com/nguyenthiyen2692-bit/yoga-yensac-clips | `214f57d` | Film workflow, kịch bản/storyboard CVG, `media/` clip |

## Trong Library (store) vs trên Git

- **Đồng bộ từ mantra:** `README.md`, `PHILOSOPHY.md`, `PRINCIPLES.md`, `TEAM.md`, `docs/` (trừ tài liệu chỉ của Project), `.agents/brand-context.md` (stub), `rules/`, `scripts/lint-copy.py`, `knowledge/yoga-ai/**`.
- **Chỉ trên Library:** [`repo-split-brand-clip-plan.md`](repo-split-brand-clip-plan.md), `internal/**` — không push ngược lên mantra.
- **Không giữ bản sao clip/brand trong Library** sau phase 2 thin — mở repo **brand** hoặc **clips** ở SHA trên.

Chi tiết kế hoạch tách: [`repo-split-brand-clip-plan.md`](repo-split-brand-clip-plan.md).