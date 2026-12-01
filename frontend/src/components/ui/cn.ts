/** Join class names, skipping falsy values. (Tiny local helper instead of a dependency.) */
export function cn(...parts: Array<string | false | null | undefined>): string {
  return parts.filter(Boolean).join(" ");
}
