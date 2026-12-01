import { Button } from "~/components/ui/Button";
import { Card, Skeleton } from "~/components/ui/Layout";
import { useT } from "~/i18n";

import { PackageCard } from "./PackageCard";
import { usePackages } from "./usePackages";

export function PackageGrid() {
  const { t } = useT();
  const { data, isPending, isError, refetch } = usePackages();

  if (isPending) {
    return (
      <div className="grid gap-6 lg:grid-cols-3" aria-busy="true" aria-label={t.common.loading}>
        {[0, 1, 2].map((i) => (
          <Card key={i}>
            <Skeleton className="h-4 w-1/3" />
            <Skeleton className="mt-4 h-12 w-1/2" />
            <Skeleton className="mt-6 h-11 w-full" />
            <Skeleton className="mt-6 h-24 w-full" />
          </Card>
        ))}
      </div>
    );
  }
  if (isError) {
    return (
      <Card role="alert" className="flex flex-col items-start gap-4">
        <p className="text-fg-muted">{t.common.loadError}</p>
        <Button variant="secondary" onClick={() => refetch()}>
          {t.common.retry}
        </Button>
      </Card>
    );
  }
  return (
    <div className="grid gap-6 pt-3 lg:grid-cols-3">
      {data.map((pkg) => (
        <PackageCard key={pkg.code} pkg={pkg} />
      ))}
    </div>
  );
}

export function PackageComparison() {
  const { t } = useT();
  const { data } = usePackages();
  if (!data) return null;
  const th = "px-4 py-3 text-start text-xs font-semibold uppercase tracking-wide text-fg-muted";
  const td = "px-4 py-3 text-start text-sm";
  return (
    <div className="overflow-x-auto rounded-[var(--radius-card)] border border-border">
      <table className="w-full min-w-[32rem] border-collapse">
        <caption className="sr-only">{t.programs.compareTitle}</caption>
        <thead className="bg-surface-strong">
          <tr>
            <th scope="col" className={th}>
              {t.programs.table.package}
            </th>
            <th scope="col" className={th}>
              {t.programs.table.sessions}
            </th>
            <th scope="col" className={th}>
              {t.programs.table.validity}
            </th>
            <th scope="col" className={th}>
              {t.programs.table.perSession}
            </th>
            <th scope="col" className={th}>
              {t.programs.table.total}
            </th>
          </tr>
        </thead>
        <tbody>
          {data.map((p) => (
            <tr key={p.code} className="border-t border-border bg-surface">
              <th scope="row" className={`${td} font-semibold text-fg`}>
                {p.name}
              </th>
              <td className={td}>{p.sessions}</td>
              <td className={td}>{p.validity_days}</td>
              <td className={td}>{p.price_per_session.formatted}</td>
              <td className={`${td} font-semibold text-fg`}>{p.price.formatted}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
