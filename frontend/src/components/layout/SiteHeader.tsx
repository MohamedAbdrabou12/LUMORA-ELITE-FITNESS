import { useEffect, useRef, useState } from "react";
import { NavLink, useLocation } from "react-router";

import { Wordmark } from "~/components/brand/Wordmark";
import { LanguageToggle } from "~/components/theme/LanguageToggle";
import { ThemeToggle } from "~/components/theme/ThemeToggle";
import { ButtonLink } from "~/components/ui/Button";
import { Container } from "~/components/ui/Layout";
import { cn } from "~/components/ui/cn";
import { primaryNav } from "~/content/site";
import { useT } from "~/i18n";

function navClass({ isActive }: { isActive: boolean }) {
  return cn(
    "relative py-2 text-sm font-medium transition-colors",
    isActive
      ? "text-accent-text after:absolute after:inset-x-0 after:-bottom-0.5 after:h-0.5 after:bg-accent-text"
      : "text-fg-muted hover:text-fg",
  );
}

export function SiteHeader() {
  const { t } = useT();
  const location = useLocation();
  // The menu remembers the page it was opened on, so navigating closes it (no effect needed).
  const [openedOn, setOpenedOn] = useState<string | null>(null);
  const open = openedOn === location.pathname;
  const setOpen = (value: boolean) => setOpenedOn(value ? location.pathname : null);
  const menuButton = useRef<HTMLButtonElement>(null);

  // Escape closes the menu and returns focus to the toggle.
  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setOpenedOn(null);
        menuButton.current?.focus();
      }
    };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [open]);

  return (
    <header className="sticky top-0 z-40 border-b border-border bg-bg/85 backdrop-blur supports-[backdrop-filter]:bg-bg/70">
      <a
        href="#main"
        className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-3 focus:z-50 focus:rounded-md focus:bg-accent focus:px-3 focus:py-2 focus:text-on-accent"
      >
        Skip to content
      </a>
      <Container className="flex h-18 items-center justify-between gap-6">
        <Wordmark />

        <nav aria-label="Main" className="hidden lg:block">
          <ul className="flex items-center gap-8">
            {primaryNav.map((item) => (
              <li key={item.to}>
                <NavLink to={item.to} end={item.to === "/"} className={navClass}>
                  {t.nav[item.key]}
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>

        <div className="flex items-center gap-1.5 sm:gap-2">
          <span className="hidden sm:contents">
            <LanguageToggle />
          </span>
          <ThemeToggle />
          <span className="hidden sm:contents">
            <ButtonLink to="/login" variant="secondary" size="sm">
              {t.nav.login}
            </ButtonLink>
          </span>
          <ButtonLink to="/booking" size="sm">
            {t.nav.book}
          </ButtonLink>
          <button
            ref={menuButton}
            type="button"
            className="inline-flex size-10 items-center justify-center rounded-[var(--radius-control)] border border-border lg:hidden"
            aria-expanded={open}
            aria-controls="mobile-menu"
            aria-label={open ? "Close menu" : "Open menu"}
            onClick={() => setOpen(!open)}
          >
            <svg
              aria-hidden="true"
              viewBox="0 0 24 24"
              className="size-5"
              fill="none"
              stroke="currentColor"
              strokeWidth="2"
            >
              {open ? <path d="M6 6l12 12M18 6 6 18" /> : <path d="M4 7h16M4 12h16M4 17h16" />}
            </svg>
          </button>
        </div>
      </Container>

      <div id="mobile-menu" hidden={!open} className="border-t border-border lg:hidden">
        <Container className="py-4">
          <nav aria-label="Mobile">
            <ul className="flex flex-col">
              {primaryNav.map((item) => (
                <li key={item.to}>
                  <NavLink
                    to={item.to}
                    end={item.to === "/"}
                    className={({ isActive }) =>
                      cn(
                        "block rounded-md px-2 py-3 text-base",
                        isActive ? "text-accent-text" : "text-fg hover:bg-fg/5",
                      )
                    }
                  >
                    {t.nav[item.key]}
                  </NavLink>
                </li>
              ))}
              <li className="mt-2 sm:hidden">
                <LanguageToggle className="w-full" />
              </li>
              <li className="mt-2 sm:hidden">
                <ButtonLink to="/login" variant="secondary" block>
                  {t.nav.login}
                </ButtonLink>
              </li>
            </ul>
          </nav>
        </Container>
      </div>
    </header>
  );
}
