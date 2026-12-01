# Asset Inventory

Inspected: **2026-12-01**. Source: `reference/` (git-ignored; **no images are stored in this repository**).

## Summary

| Source | Count | Usable for the public website today? |
|---|---|---|
| `Lumora_Luxury_Personal_Training_Brochure (1).pdf` | 1 PDF, 3 pages | ✅ Text and pricing (transcribed into [REQUIREMENTS.md](REQUIREMENTS.md#official-packages)) |
| `جيم.zip` ("gym") | 8 JPEG images | ❌ **None. Authorization and provenance are unverified** |
| Promotional video (~30 s) | — | Not yet supplied |
| Logo files | — | Not supplied. The brochure uses a text wordmark only |

## ⚠️ Critical finding: provenance of the transformation photos

All 8 images are before/after compilations shared through WhatsApp (no EXIF metadata, filenames `WhatsApp Image 2026-11-29 …`). Several **visibly come from other businesses or social-media accounts**:

| Evidence | Image |
|---|---|
| Third-party branding "JR Fitness", the handle "@fareed bin majeed", a **₹ (Indian rupee)** price icon, and the text "ONLINE TRAINING" and "Dm for customized Diet and workout plan" | #6 |
| Instagram-story overlays (emoji captions "2024 😞 / 2025 😈") | #2 |
| Captions overlaid by an unknown third party ("Two and half months", "2and a half months 10.2kg fat down") | #5, #8 |
| "After" photos taken in commercial gyms with other branding (red "FF…" wall; branded gym interiors). This conflicts with Lumora's at-home / residential / outdoor model | #4, #5, #7, #8 |

**Conclusion:** we cannot assume these are Lumora clients. Publishing them could:
- misrepresent results as Lumora's (misleading advertising),
- infringe copyright of the original creators, and
- breach the privacy of the people pictured, who appear semi-nude in several images.

**Decision:** none of these images will be published, processed for production, or uploaded until the owner confirms for each one (OQ-01, OQ-02):
1. the person is a genuine Lumora client trained by Lumora,
2. written consent exists for website and marketing use, and
3. the stated duration and results are verified.

Until then, the Transformations page uses **clearly labelled sample placeholders** (non-photographic illustrations, labelled "Sample — not a real client").

## Image inventory

Filenames are the originals in the archive. "#" is the archive order.

| # | Original filename | Dimensions | Size | Subject | Before/after layout | Quality | Potential use (only if authorized) | Required improvements |
|---|---|---|---|---|---|---|---|---|
| 1 | `WhatsApp Image 2026-11-29 at 1.35.35 PM.jpeg` | 4000×4000 | 1.48 MB | Woman, clothed, front view. Before outdoors in a park; after indoors at home | Side-by-side, 2 panels | High resolution, good focus. Mixed lighting (daylight vs indoor warm) | Strong candidate for a Transformations card. The home setting fits the brand | Split into separate before/after frames; match white balance between panels; mild exposure lift on the "after" panel; tighter consistent crop |
| 2 | `WhatsApp Image 2026-11-29 at 1.35.35 PM (1).jpeg` | 1179×1317 | 108 KB | Man, shirtless, mirror selfies | Side-by-side with "2024 😞 / 2025 😈" emoji labels | Low. Screenshot of a social story, heavy filter, overlays and specks | Not recommended | Would need overlay removal (alters original). Low resolution. Recommend a fresh original if the person is a client |
| 3 | `WhatsApp Image 2026-11-29 at 1.35.36 PM.jpeg` | 4000×4000 | 892 KB | Man, shirtless, front. Before: mirror selfie at home; after: posed against a dark wall | Side-by-side | Good resolution. Different poses and distances between panels | Candidate if authorized. Clear progress, no overlays | Normalize exposure and white balance; align crop/scale; note that pose differences affect comparability |
| 4 | `WhatsApp Image 2026-11-29 at 1.35.36 PM (1).jpeg` | 3996×3796 | 1.22 MB | Woman, clothed. Before outdoors; after mirror selfie in a commercial gym | Side-by-side | Good resolution. "After" is in a branded commercial gym | Candidate only if a Lumora client. The gym setting is off-brand | White-balance match; crop out third-party gym signage; exposure balance |
| 5 | `WhatsApp Image 2026-11-29 at 1.35.36 PM (2).jpeg` | 1179×1450 | 122 KB | Man, shirtless, side profile. "After" in a commercial gym | Side-by-side with "Two and half months" caption | Low. Screenshot with a third-party caption | Not recommended | Caption, low resolution and third-party gym branding |
| 6 | `WhatsApp Image 2026-11-29 at 1.35.36 PM (3).jpeg` | 1179×1577 | 138 KB | Man, shirtless, side profile, 3 stages | Triptych with "82 KG / 78 KG / 75 kg", "ONLINE TRAINING", "DURATION: 34 DAYS", **JR Fitness logo**, **@fareed bin majeed**, ₹ icon | Low. A third party's marketing graphic | ❌ **Do not use.** Clearly another business's advertisement | — |
| 7 | `WhatsApp Image 2026-11-29 at 1.35.37 PM.jpeg` | 1179×1186 | 160 KB | Woman, clothed. Before in traditional dress; after front + side in a commercial gym with red branded wall | Triptych with "BEFORE / AFTER" text and red border | Medium. Screenshot with overlays and a third-party gym backdrop | Not recommended | Overlays, border, third-party branding |
| 8 | `WhatsApp Image 2026-11-29 at 1.35.37 PM (1).jpeg` | 1179×2096 | 163 KB | Man, shirtless. Before side + back at home; after flexing against a branded wall | Vertical story (3 photos) with "2and a half months 10.2kg fat down" | Low. Story screenshot with an unverified numeric claim | Not recommended | Numeric claim unverified; overlays; low resolution |

### Pairs
Every file is already a composite before/after (no separate files to pair). #1, #3 and #4 have enough resolution to be split into individual frames if authorized.

### Brand suitability notes
Lumora's positioning is premium, at-home / residential / outdoor training in the UAE. Only #1 and #3 match this visually. The others show commercial gyms, social-media overlays or third-party marketing.

## Brochure (PDF)

| Property | Value |
|---|---|
| Pages | 3 (A4 portrait) |
| Size | 31 KB |
| Visual style | Near-black background (`#111`), champagne-gold accents (approx. `#C9A45C`), white sans-serif type, thin gold border frames |
| Content | Brand header, tagline, "Train with purpose" intro, 3 package cards (Gold marked "Most Popular"), comparison table, closing tagline |
| Use | Source of truth for packages; colour reference for the design system |
| Missing | Logo mark, photography, trainer info, email, social links, address/service-area detail, terms |

## Media still needed

| Asset | Purpose | Notes |
|---|---|---|
| Promotional video (~30 s) | Hero | Will be encoded to 1080p and 720p H.264 MP4 (+ WebM), poster frame, captions (`.vtt`) |
| Logo (vector SVG) | Header, favicon, OG image | Currently only a text wordmark exists |
| Authorized lifestyle photography | Hero fallback, About, How It Works, Locations | Trainers working with clients at home / residential gyms / outdoors in the UAE. Licensed stock acceptable as an interim |
| Trainer portraits + verified bios | Trainer section | With written consent |
| Verified transformation stories | Transformations | With written consent and verified results |

## Processing pipeline (Phase 3, for authorized media only)

1. Copy originals to private storage (never Git).
2. Natural corrections: exposure, white balance, colour, light sharpening, noise reduction, crop. **No liquify, body reshaping or generative fill.**
3. Export responsive variants: 480 / 768 / 1080 / 1600 px wide in AVIF, WebP and JPEG fallback; strip metadata.
4. Record consent reference and processing notes in the `testimonials` row.
