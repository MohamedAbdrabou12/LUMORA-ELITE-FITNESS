/**
 * Media served from MEDIA_BASE: the local git-ignored folder in development, private
 * storage/CDN in production (ADR-002, docs/MEDIA_INVENTORY.md). Client photos never ship
 * inside the repository or the JS bundle.
 */
export const MEDIA_BASE: string = (import.meta.env.VITE_MEDIA_BASE_URL ?? "/media").replace(
  /\/$/,
  "",
);

export const heroVideo = {
  mp4: `${MEDIA_BASE}/video/lumora-web-720p.mp4`,
  webm: `${MEDIA_BASE}/video/lumora-web-720p.webm`,
  poster: `${MEDIA_BASE}/video/lumora-poster-1280x720.jpg`,
  captions: `${MEDIA_BASE}/video/lumora-captions.en.vtt`,
};

/** Approved transformation pairs (docs/MEDIA_INVENTORY.md). `widths` = available sizes. */
export const transformations = [
  { id: "t1", widths: [480, 800, 1200] },
  { id: "t3", widths: [480, 800, 1200] },
  { id: "t4", widths: [480, 800, 1200] },
  { id: "t8", widths: [480] },
  { id: "t2", widths: [480] },
  { id: "t5", widths: [480] },
] as const;

export type TransformationPair = (typeof transformations)[number];

export function srcSet(
  id: string,
  side: "before" | "after",
  widths: readonly number[],
  ext: "avif" | "webp",
) {
  return widths
    .map((w) => `${MEDIA_BASE}/transformations/${id}-${side}-${w}.${ext} ${w}w`)
    .join(", ");
}
