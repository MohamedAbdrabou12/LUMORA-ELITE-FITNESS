import { ApiStatus } from "~/features/system/ApiStatus";

import type { Route } from "./+types/home";

export function meta(): Route.MetaDescriptors {
  return [
    { title: "Lumora — Elite Fitness & Lifestyle | Personal Training at Your Place" },
    {
      name: "description",
      content:
        "One-on-one personal training at home, in your residential gym, or outdoors across the UAE.",
    },
  ];
}

/**
 * Phase 1 foundation page. TEMPORARY: replaced by the designed homepage in Phase 4,
 * once the visual reference has been supplied and the design system is built.
 */
export default function Home() {
  return (
    <main className="mx-auto flex min-h-dvh max-w-3xl flex-col justify-center gap-6 px-4 py-16">
      <p className="text-xs uppercase tracking-[0.3em] opacity-70">Development preview</p>
      <h1 className="text-4xl font-semibold tracking-tight sm:text-5xl">
        LUMORA
        <span className="block text-base font-normal tracking-[0.25em] opacity-80">
          ELITE FITNESS &amp; LIFESTYLE
        </span>
      </h1>
      <p className="text-lg">Personal training, at your place.</p>
      <ApiStatus />
    </main>
  );
}
