import { cn } from "~/components/ui/cn";
import { useLocale, useT } from "~/i18n";

export function LanguageToggle({ className }: { className?: string }) {
  const [locale, setLocale] = useLocale();
  const { t } = useT();
  const next = locale === "en" ? "ar" : "en";
  return (
    <button
      type="button"
      onClick={() => setLocale(next)}
      aria-label={t.nav.languageLabel}
      lang={next}
      className={cn(
        "inline-flex h-10 items-center justify-center rounded-[var(--radius-control)] border border-border px-3 text-sm font-semibold text-fg transition-colors hover:border-fg-subtle",
        className,
      )}
    >
      {t.nav.language}
    </button>
  );
}
