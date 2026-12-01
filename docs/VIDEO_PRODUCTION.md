# Marketing Video: Production Record

**Status:** Rendered and inspected (2026-12-02). Files are in `media/exports/video/` (git-ignored: they contain client photos, ADR-002).

## Source material
- **No video footage was supplied.** The archive contains only before/after photo composites (`docs/MEDIA_INVENTORY.md`).
- So this is a **motion edit of the approved stills**: slow push-ins, before→after wipe reveals and kinetic typography. Every client scene is captioned **"Real client photos, shared with permission"**, and stills are never presented as training footage. No one is shown "performing exercises".
- Pairs used: t1, t3, t4, t8, t2 (approved; #6 excluded, #7 held back).

## Music
**Original composition**, synthesized by `scripts/media/compose_music.py` (116 BPM, A minor, kick, hats, sub-bass, pad). It contains no samples and no third-party audio, so there is **no licensing exposure**. Mastered to **−14 LUFS integrated, LRA 3 LU** (measured with ffmpeg `ebur128`), the common target for social platforms. A licensed track can replace `lumora-music-original.wav` and the videos can be re-rendered with one command.

## Storyboard (main, 30 s)
| Time | Scene |
|---|---|
| 0–3 s | Wordmark reveal, "Elite Fitness & Lifestyle" |
| 3–6 s | "PERSONAL TRAINING, AT YOUR PLACE." (brochure tagline) |
| 6–21 s | Five client before→after reveals: "Real journeys / Real people / Real clients / Personal coaching / Consistent work" |
| 21–25 s | One-on-one coaching · at home, residential gym or outdoors · across the UAE |
| 25–30 s | CTA: **Book your session**, WhatsApp +971 55 161 2360, service areas |

**Claims policy:** no numbers, durations, guarantees or health outcomes. Captions describe the photos ("real clients"), never a result attributed to a programme.

## Deliverables (inspected with ffprobe)
| File | Use | Spec |
|---|---|---|
| `lumora-main-1080p.mp4` | Website feature / YouTube / general | 1920×1080, H.264 CRF 18, AAC, 30.0 s |
| `lumora-vertical-1080x1920.mp4` | Instagram/TikTok/Facebook Reels | 1080×1920, 30.0 s |
| `lumora-ad-15s-vertical.mp4` | Paid social (Stories/Reels) | 1080×1920, 15 s, opens on a transformation, CTA last 5 s |
| `lumora-ad-15s-landscape.mp4` | Paid placements (feed/YouTube) | 1920×1080, 15 s |
| `lumora-web-720p.mp4` / `.webm` | Website hero (muted autoplay) | 1280×720, **no audio**, faststart; ≈ 0.6 / 0.7 MB |
| `lumora-poster-1280x720.jpg` | Hero poster / fallback | |
| `lumora-captions.en.vtt` | Accessibility captions (on-screen text) | WebVTT |

The website hero (`HeroVideo`) reads these from `MEDIA_BASE/video/`. For local development they're copied to `frontend/public/media/video/` (git-ignored). In production they're uploaded to private storage/CDN.

## Re-render
```powershell
python -I scripts/media/compose_music.py media/exports/video/lumora-music-original.wav 30
python -I scripts/media/render_video.py <path-to-ffmpeg.exe> frontend/public/media/transformations `
  media/exports/video/lumora-music-original.wav media/exports/video frontend/node_modules
```
Tooling: FFmpeg 9.1 (installed via `winget install Gyan.FFmpeg`, user scope), Pillow 13, NumPy. Fonts are the website's own self-hosted Anton/Inter.

## Not yet possible
- **Real training footage:** none supplied. When provided, it can replace the photo scenes without changing the site (same file names).
- **Arabic captions version:** planned. The renderer needs an Arabic display face first (Anton has no Arabic glyphs).
