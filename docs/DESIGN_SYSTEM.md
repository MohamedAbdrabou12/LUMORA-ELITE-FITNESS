# Design System

**Source:** two reference images supplied by the owner on 2026-12-02 (dark fitness websites with a lime accent). They define the **visual direction only**. Their brand names, logos, copy, photography and prices are not used.

## How the colours were obtained
Values were **measured from image pixels** (Pillow), not estimated by eye:
- **Fills** come from the most frequent colour inside flat UI regions: button fills, card surfaces, page background.
- **1-px borders and dividers** come from scanning pixel rows across card edges.
- Lime averages across the whole image were discarded because the lime backdrop *behind* the mockups skews them.

| Token | Dark (measured) | Light (derived) | Use |
|---|---|---|---|
| `bg` | `#0D0D0D` (ref A page) | `#F7F7F2` | Page background |
| `surface` | `#121212` (ref B page/cards) | `#FFFFFF` | Cards, footer, inputs |
| `surface-strong` | `#262626` (ref B secondary buttons) | `#EBEBE4` | Secondary buttons, skeletons |
| `border` | `#262626` (ref B card edge / divider) | `#DCDCD3` | Borders, dividers |
| `fg` | `#FFFFFF` | `#0D0D0D` | Headings, body |
| `fg-muted` | `#B6B6B6` (ref B feature text) | `#45453F` | Secondary text |
| `fg-subtle` | `#919191` (ref B body text) | `#63635B` | Hints, captions |
| `accent` | **`#CDFF00`** (ref B button fills) | `#CDFF00` | Primary buttons, highlights |
| `accent-hover` | `#E9FF32` (ref A buttons) | `#D8FF3D` | Hover state |
| `on-accent` | `#0D0D0D` | `#0D0D0D` | Text on lime |
| `accent-text` | `#CDFF00` | `#4D6600` | Lime-coloured text, links, focus ring |
| `accent-edge` | transparent | `#4D6600` | Outline on lime fills in light mode |

The reference images show only dark mode, so the light theme is **derived** and contrast-checked.

## Contrast (WCAG 2.2 AA), computed
| Pair | Ratio |
|---|---|
| `fg` / `bg` (dark) | 19.4 |
| `fg-muted` / `bg` (dark) | 9.6 |
| `fg-subtle` / `surface` (dark) | 5.9 |
| `on-accent` / `accent` | 16.6 |
| `accent-text` / `bg` (dark) | 16.6 |
| `fg` / `bg` (light) | 18.1 |
| `fg-muted` / `bg` (light) | 9.0 |
| `fg-subtle` / `surface` (light) | 6.1 |
| `accent-text` / `surface` (light) | 6.5 |

**Light-mode caveat:** lime on near-white is **1.09:1**, so filled lime controls in light mode get a `#4D6600` edge to satisfy WCAG 1.4.11 (non-text contrast, 3:1).

## Typography
| Role | Typeface | Why |
|---|---|---|
| Display (headings) | **Anton**, uppercase, tight leading | Matches the heavy condensed headlines in reference A |
| Body / UI | **Inter Variable** | Matches the clean sans in reference B |

Both are SIL OFL and **self-hosted** via `@fontsource`. Loading from Google's CDN would send every visitor's IP to Google. Arabic falls back to the system/Noto Sans Arabic stack until an Arabic display face is chosen.

## Shape, spacing, motion
- Radius: controls `0.5rem`, cards `1rem`. Cards: 1-px `border`, highlighted card uses an `accent` border plus a "Most Popular" badge straddling the top edge (reference B).
- Container: max width 80 rem; gutters 16 / 24 / 32 px. Sections: 64 px vertical (96 px ≥ 640 px).
- Motion: short (≤ 200 ms) colour/translate transitions with `ease-out-quint`. **All animation is disabled under `prefers-reduced-motion`.**

## Theming
- Dark is the default. `<html data-theme>` is the single source of truth, set **before paint** by `/theme-init.js` (an external file, no inline script, CSP-friendly).
- The visitor's choice is stored in `localStorage` (a per-device convenience only).
- Components use semantic Tailwind tokens (`bg-surface`, `text-fg-muted`, `bg-accent` …) and never raw hex values.

## Components (`frontend/src/components`)
`Button`, `ButtonLink`, `ButtonAnchor`; `Container`, `Section`, `Eyebrow`, `DisplayHeading`, `Lead`, `Card`, `Badge`, `Skeleton`; `TextField`, `TextAreaField`, `SelectField`, `CheckboxField` (labels, `aria-invalid`, `aria-describedby`); `ThemeToggle`; `Wordmark` (**temporary** until a logo is supplied, OQ-11); `SiteHeader` (skip link, accessible mobile menu, Escape to close); `SiteFooter` (renders only verified contact details).

Review them all at **`/styleguide`** (`noindex`) in both themes.
