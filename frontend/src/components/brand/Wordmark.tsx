import { Link } from "react-router";

import { cn } from "~/components/ui/cn";
import { site } from "~/content/site";

/**
 * TEMPORARY text wordmark. No logo file has been supplied yet (OQ-11).
 * Replace with the official logo when provided; nothing else needs to change.
 */
export function Wordmark({ className, compact }: { className?: string; compact?: boolean }) {
  return (
    <Link
      to="/"
      aria-label={`${site.name} ${site.descriptor}, home`}
      className={cn("inline-flex flex-col leading-none", className)}
      data-temporary-brand="true"
    >
      <span className="font-display text-2xl tracking-[0.06em] text-fg">
        LUMOR<span className="text-accent-text">A</span>
      </span>
      {compact ? null : (
        <span className="mt-1 hidden whitespace-nowrap text-[0.6rem] font-semibold tracking-[0.28em] text-fg-muted sm:block">
          {site.descriptor}
        </span>
      )}
    </Link>
  );
}
