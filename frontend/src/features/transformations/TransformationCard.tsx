import { Card } from "~/components/ui/Layout";
import { MEDIA_BASE, type TransformationPair, srcSet } from "~/content/media";
import { useT } from "~/i18n";

function Panel({
  pair,
  side,
  label,
  alt,
}: {
  pair: TransformationPair;
  side: "before" | "after";
  label: string;
  alt: string;
}) {
  const w = pair.widths[0];
  return (
    <figure className="relative overflow-hidden rounded-xl bg-surface-strong">
      <picture>
        <source
          type="image/avif"
          srcSet={srcSet(pair.id, side, pair.widths, "avif")}
          sizes="(min-width: 1024px) 20vw, 45vw"
        />
        <source
          type="image/webp"
          srcSet={srcSet(pair.id, side, pair.widths, "webp")}
          sizes="(min-width: 1024px) 20vw, 45vw"
        />
        <img
          src={`${MEDIA_BASE}/transformations/${pair.id}-${side}-${w}.webp`}
          alt={alt}
          width={480}
          height={800}
          loading="lazy"
          decoding="async"
          className="aspect-[3/5] size-full object-contain"
        />
      </picture>
      <figcaption
        className={
          side === "after"
            ? "absolute bottom-2 start-2 rounded-md bg-accent px-2 py-0.5 font-display text-sm uppercase text-on-accent"
            : "absolute bottom-2 start-2 rounded-md border border-border bg-bg px-2 py-0.5 font-display text-sm uppercase text-fg"
        }
      >
        {label}
      </figcaption>
    </figure>
  );
}

export function TransformationCard({ pair, index }: { pair: TransformationPair; index: number }) {
  const { t, fmt } = useT();
  const client = fmt(t.transformations.clientLabel, { n: index + 1 });
  return (
    <Card className="p-3 sm:p-4">
      <h3 className="sr-only">{client}</h3>
      <div className="grid grid-cols-2 gap-2">
        <Panel
          pair={pair}
          side="before"
          label={t.transformations.before}
          alt={`${client}: ${t.transformations.before}`}
        />
        <Panel
          pair={pair}
          side="after"
          label={t.transformations.after}
          alt={`${client}: ${t.transformations.after}`}
        />
      </div>
    </Card>
  );
}
