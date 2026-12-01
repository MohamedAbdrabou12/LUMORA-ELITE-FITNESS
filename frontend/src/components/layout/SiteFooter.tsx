import { Link } from "react-router";

import { Wordmark } from "~/components/brand/Wordmark";
import { Container } from "~/components/ui/Layout";
import { primaryNav, site } from "~/content/site";
import { useT } from "~/i18n";

export function SiteFooter() {
  const { t } = useT();
  const legal = [
    { to: "/privacy", label: t.footer.privacy },
    { to: "/terms", label: t.footer.terms },
  ];
  const socials = Object.entries(site.social).filter(([, url]) => Boolean(url)) as [
    string,
    string,
  ][];
  return (
    <footer className="mt-auto border-t border-border bg-surface">
      <Container className="grid gap-10 py-14 sm:grid-cols-2 lg:grid-cols-4">
        <div className="flex flex-col gap-4">
          <Wordmark />
          <p className="max-w-xs text-sm text-fg-muted">{t.footer.blurb}</p>
        </div>

        <nav aria-label="Footer">
          <h2 className="mb-3 text-sm font-semibold text-fg">{t.footer.explore}</h2>
          <ul className="flex flex-col gap-2 text-sm">
            {primaryNav.map((item) => (
              <li key={item.to}>
                <Link to={item.to} className="text-fg-muted hover:text-fg">
                  {t.nav[item.key]}
                </Link>
              </li>
            ))}
            <li>
              <Link to="/booking" className="text-fg-muted hover:text-fg">
                {t.footer.book}
              </Link>
            </li>
          </ul>
        </nav>

        <div>
          <h2 className="mb-3 text-sm font-semibold text-fg">{t.footer.contact}</h2>
          <ul className="flex flex-col gap-2 text-sm">
            <li>
              <a
                href={site.whatsappUrl}
                target="_blank"
                rel="noopener noreferrer"
                className="text-fg-muted hover:text-fg"
              >
                WhatsApp: <span dir="ltr">{site.phoneDisplay}</span>
              </a>
            </li>
            <li>
              <a href={site.phoneHref} className="text-fg-muted hover:text-fg">
                {t.common.call}: <span dir="ltr">{site.phoneDisplay}</span>
              </a>
            </li>
            {site.email ? (
              <li>
                <a href={`mailto:${site.email}`} className="text-fg-muted hover:text-fg">
                  {site.email}
                </a>
              </li>
            ) : null}
            {socials.map(([name, url]) => (
              <li key={name}>
                <a
                  href={url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="capitalize text-fg-muted hover:text-fg"
                >
                  {name}
                </a>
              </li>
            ))}
          </ul>
        </div>

        <div>
          <h2 className="mb-3 text-sm font-semibold text-fg">{t.footer.legal}</h2>
          <ul className="flex flex-col gap-2 text-sm">
            {legal.map((item) => (
              <li key={item.to}>
                <Link to={item.to} className="text-fg-muted hover:text-fg">
                  {item.label}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      </Container>
      <div className="border-t border-border">
        <Container className="flex flex-col gap-2 py-6 text-xs text-fg-subtle sm:flex-row sm:justify-between">
          <p>
            © {new Date().getFullYear()} {site.name} {site.descriptor}
          </p>
          <p>Mobile • Doorstep • Wellness</p>
        </Container>
      </div>
    </footer>
  );
}
