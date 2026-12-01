import { ButtonLink } from "~/components/ui/Button";
import { Badge, Card } from "~/components/ui/Layout";
import { cn } from "~/components/ui/cn";
import { useT } from "~/i18n";
import { featureLabel, idealForLabel } from "~/i18n/packageFeatures";
import type { TrainingPackage } from "~/services/endpoints";

export function PackageCard({ pkg }: { pkg: TrainingPackage }) {
  const { t, locale, fmt } = useT();
  const popular = pkg.is_most_popular;
  return (
    <Card highlighted={popular} className="relative flex flex-col">
      {popular ? (
        <Badge className="absolute -top-3 left-1/2 -translate-x-1/2">{t.common.mostPopular}</Badge>
      ) : null}
      <p className="text-xs font-semibold tracking-[0.2em] text-fg-muted uppercase">
        {pkg.name} · {pkg.tier_label}
      </p>
      <p className="mt-3 flex items-baseline gap-2">
        <span className="font-display text-5xl text-fg">{pkg.price.formatted}</span>
      </p>
      <p className="mt-1 text-sm text-accent-text">
        {pkg.price_per_session.formatted} {t.common.perSession}
      </p>
      <p className="mt-4 text-sm text-fg-muted">
        {pkg.sessions} {t.common.sessions} · {pkg.validity_days} {t.common.days}
      </p>
      <ButtonLink
        to={`/booking?package=${encodeURIComponent(pkg.code)}`}
        variant={popular ? "primary" : "secondary"}
        block
        className="mt-6"
      >
        {fmt(t.common.selectPackage, { name: pkg.name })}
      </ButtonLink>
      <hr className="my-6 border-border" />
      <ul className="flex flex-col gap-3 text-sm">
        {pkg.features.map((f) => (
          <li key={f} className="flex items-start gap-3">
            <CheckIcon />
            <span className="text-fg">{featureLabel(f, locale)}</span>
          </li>
        ))}
      </ul>
      {pkg.ideal_for ? (
        <p className={cn("mt-6 text-xs text-fg-subtle")}>
          <span className="font-semibold text-accent-text">{t.common.idealFor}: </span>
          {idealForLabel(pkg.ideal_for, locale)}
        </p>
      ) : null}
    </Card>
  );
}

function CheckIcon() {
  return (
    <svg
      aria-hidden="true"
      viewBox="0 0 20 20"
      className="mt-0.5 size-5 shrink-0 rounded border border-accent-text p-0.5 text-accent-text"
      fill="none"
      stroke="currentColor"
      strokeWidth="2.5"
    >
      <path d="M5 10.5l3 3 7-7" />
    </svg>
  );
}
