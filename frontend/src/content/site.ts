/**
 * Verified public business details. Anything not yet confirmed by the owner is `null` and
 * is simply not rendered: never invent URLs, emails or claims (docs/OPEN_QUESTIONS.md).
 */
export const site = {
  name: "LUMORA",
  descriptor: "ELITE FITNESS & LIFESTYLE",
  tagline: "Personal training, at your place.",
  whatsappNumber: "971551612360",
  whatsappUrl: "https://wa.me/971551612360",
  phoneDisplay: "+971 55 161 2360",
  phoneHref: "tel:+971551612360",
  email: null as string | null, // OQ-22
  social: {
    instagram: null as string | null, // OQ-22
    facebook: null as string | null,
    tiktok: null as string | null,
  },
} as const;

export const primaryNav = [
  { to: "/", label: "Home" },
  { to: "/about", label: "About" },
  { to: "/programs", label: "Programs" },
  { to: "/transformations", label: "Transformations" },
  { to: "/contact", label: "Contact" },
] as const;

export function whatsappLink(message?: string): string {
  return message ? `${site.whatsappUrl}?text=${encodeURIComponent(message)}` : site.whatsappUrl;
}
