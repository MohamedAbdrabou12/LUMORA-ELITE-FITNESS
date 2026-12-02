# Media Assets Catalog

_Verified on disk 2026-12-02. **Originals are never modified. Client media is never committed to Git** (ADR-002; CI forbidden-files check)._ Processing details: [docs/MEDIA_INVENTORY.md](docs/MEDIA_INVENTORY.md), [docs/VIDEO_PRODUCTION.md](docs/VIDEO_PRODUCTION.md).

## Originals: `reference/` (git-ignored, untouched)
| File | Type | Use | Rights / status |
|---|---|---|---|
| `Lumora_Luxury_Personal_Training_Brochure (1).pdf` | Brochure (3 pp.) | **Authoritative package data** | Owner's |
| `جيم.zip` → 8 JPEGs | Client before/after composites | Transformations, social, ads, video | **Owner-approved 2026-12-02** for website + marketing. #6 **excluded** (another business's advert); #7 **held back** (third-party gym logo) |
| `3.png`, `9.png` | Design references (same as the 2 images attached in chat) | **Basis of the design system** (measured palette) | Third-party websites: visual direction only, never reused |
| `1.png`, `2.png`, `4j.png`, `5.png`–`8.png`, `10.png`–`13.png` | Design moodboard (other fitness brands' sites) | Layout/typography direction; mostly **gold/amber** accents (open decision DEC-01) | Third-party: never reused (names, copy, photos, invented stats) |
| `README.md` | Folder notice | | |

No supplied **logo**, **trainer photos**, **gym/training photography** or **video footage** exist yet.

## Processed / generated (git-ignored)
| Location | Content | Use | Status |
|---|---|---|---|
| `frontend/public/media/transformations/` | 75 files: `t1,t2,t3,t4,t5,t8` before/after at 480/800/1200 px (AVIF/WebP + JPEG 800), 1600-px pair composites (7.9 MB) | Website gallery + homepage | ✅ in use locally; production → private storage/CDN |
| `media/exports/t*/feed-1080x1350.jpg` ×6 | Instagram/Facebook feed | Social | ✅ |
| `media/exports/t*/story-1080x1920.jpg` ×6 | Stories/Reels covers | Social | ✅ |
| `media/exports/t*/ad-1200x628.jpg` ×6 | Link ads with "Book a session" CTA, no claims | Advertising | ✅ |
| `media/exports/contact-sheet.jpg` | QA sheet of all crops | Internal | ✅ |
| `media/exports/video/lumora-main-1080p.mp4` | 30.0 s, 1920×1080, H.264/AAC, 3.8 MB | Main marketing video | ✅ inspected |
| `media/exports/video/lumora-vertical-1080x1920.mp4` | 30.0 s, 9:16 | Reels/TikTok | ✅ |
| `media/exports/video/lumora-ad-15s-vertical.mp4` / `-landscape.mp4` | 14.9 s with CTA | Paid social | ✅ |
| `media/exports/video/lumora-web-720p.mp4` / `.webm` | No audio, 0.6/0.7 MB | Website hero | ✅ copied to `frontend/public/media/video/` |
| `media/exports/video/lumora-poster-1280x720.jpg`, `lumora-captions.en.vtt` | Poster, captions | Hero | ✅ |
| `media/exports/video/lumora-music-original.wav` | 30 s original synthesized track (−14 LUFS after mastering) | Video soundtrack | ✅ no licensing exposure |

## Production scripts (in Git)
| Script | Purpose |
|---|---|
| `scripts/media/process_transformations.py` + `transformations.json` | Crops (exact boxes), natural corrections, web/social/ad exports |
| `scripts/media/compose_music.py` | Original music composition |
| `scripts/media/render_video.py` | All video versions, poster, captions |

**Editable project files:** the video is defined in code (`render_video.py`: storyboard, timings, captions), which is the editable source. Changing text or timings and re-running reproduces every version. No proprietary editor project exists.

## Outstanding
- Arabic-caption video (needs an Arabic display font) · real footage when supplied · logo · trainer photography · owner review of #7 · production upload to private storage/CDN.
