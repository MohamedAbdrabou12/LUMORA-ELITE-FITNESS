import type { Config } from "@react-router/dev/config";

// ADR-004: static output (no runtime Node server). Public marketing routes are
// pre-rendered at build time for SEO; authenticated areas render client-side.
export default {
  appDirectory: "src/app",
  ssr: false,
  async prerender() {
    return ["/", "/about", "/programs", "/transformations", "/contact", "/booking"];
  },
} satisfies Config;
