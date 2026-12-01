import { useCallback, useSyncExternalStore } from "react";

export type Theme = "dark" | "light";
const KEY = "lumora:theme";

function getSnapshot(): Theme {
  return document.documentElement.getAttribute("data-theme") === "light" ? "light" : "dark";
}

function getServerSnapshot(): Theme {
  return "dark"; // pre-rendered HTML is dark by default
}

function subscribe(onChange: () => void): () => void {
  const observer = new MutationObserver(onChange);
  observer.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  return () => observer.disconnect();
}

/**
 * Dark by default. The `data-theme` attribute on <html> is the single source of truth
 * (set before paint by /theme-init.js); the choice is remembered per device.
 */
export function useTheme(): [Theme, (next: Theme) => void] {
  const theme = useSyncExternalStore(subscribe, getSnapshot, getServerSnapshot);
  const setTheme = useCallback((next: Theme) => {
    document.documentElement.setAttribute("data-theme", next);
    try {
      window.localStorage.setItem(KEY, next);
    } catch {
      /* storage blocked: the theme still applies for this page view */
    }
  }, []);
  return [theme, setTheme];
}
