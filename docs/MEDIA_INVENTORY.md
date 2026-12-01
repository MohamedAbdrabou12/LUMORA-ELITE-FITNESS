# Media Inventory & Processing Record

## Authorization
On **2026-12-02** the owner confirmed in writing (project session record) that the people pictured in the supplied transformation photos agreed to their use on the Lumora website and in marketing. This is the consent reference for the `media_assets` / `testimonials` records (`consent_reference = "owner-confirmation-2026-12-02"`).

Owner rules applied: no other brands' images as Lumora assets; no altered bodies; no fabricated or unrelated pairings; originals untouched.

## Sources (`reference/جيم.zip`, 8 images, originals never modified)
Verified by SHA-256 of the archive before and after processing (identical).

| # | Decision | Output id | Why |
|---|---|---|---|
| 1 | ✅ Used | `t1` | Clean two-panel composite, 4000×4000 |
| 2 | ✅ Used | `t2` | Story screenshot; emoji year labels cropped out. Low-res, so gallery/social |
| 3 | ✅ Used | `t3` | Clean two-panel composite |
| 4 | ✅ Used | `t4` | Clean two-panel composite |
| 5 | ✅ Used | `t5` | "Two and half months" caption cropped out (duration unverified, not published). Low-res |
| 6 | ❌ Excluded | — | **Another business's advertisement** (JR Fitness logo, handle, rupee price) |
| 7 | ⏸ Held back | — | Large third-party gym logo painted behind the subject in both "after" panels; can't be cropped without cutting the person. Owner may review |
| 8 | ✅ Used | `t8` | "10.2kg fat down" caption cropped out (numeric claim unverified, not published); side-view before + after used; back view unused |

Exact crop boxes (original pixels) are in `scripts/media/transformations.json`.

## Treatment (`scripts/media/process_transformations.py`)
The same global corrections are applied to **both panels of every pair**:
1. Grey-world white balance at 50% strength (neutralizes colour casts).
2. Auto-contrast clipping only the extreme 0.5% of tones (exposure).
3. Unified grade: 10% desaturation for a consistent premium gallery look.
4. Mild unsharp mask (radius 1.2, 60%).

**Not done, by rule:** local retouching, liquify/reshaping, skin smoothing, generative fill, background replacement, stretching. Panels are padded (never stretched) to fit layouts. Output files carry no metadata.

## Outputs

> **Client photos never go into Git.** The repository is public. Consent covers the website and marketing, not redistribution of every image variant through a public code repository. The CI forbidden-files check rejects these paths.

| Use | Location | Formats / sizes | In Git |
|---|---|---|---|
| Website gallery / cards | `frontend/public/media/transformations/` (**git-ignored**; served from disk in development, uploaded to private storage/CDN for production) | `<id>-{before,after}-{480,800,1200}` AVIF + WebP (+ JPEG at 800), `<id>-pair-1600` AVIF/WebP/JPEG (≈ 7.9 MB) | **No** (ADR-002; CI blocks it) |
| Instagram/Facebook feed | `media/exports/<id>/feed-1080x1350.jpg` | 4:5 | No (git-ignored) |
| Stories / Reels covers | `media/exports/<id>/story-1080x1920.jpg` | 9:16 | No |
| Link ads | `media/exports/<id>/ad-1200x628.jpg` | 1.91:1 with CTA, **no performance claims** | No |
| QA | `media/exports/contact-sheet.jpg` | all crops | No |

Re-generate everything with:
```powershell
python -I scripts/media/process_transformations.py "reference/جيم.zip" frontend/public/media/transformations media/exports
```

## Still needed for the brand
- **Gym/training and trainer photography:** none supplied. The archive contains only before/after composites.
- **Video footage:** none supplied. The marketing video is built from the approved stills plus motion typography, and is labelled as such (see `docs/VIDEO_PRODUCTION.md`).
- **Logo:** none supplied (OQ-11). A temporary text wordmark is in use.
