// Applies the saved theme and language before first paint (no flash).
// External file, so no inline scripts are needed (CSP-friendly).
(function () {
  try {
    var root = document.documentElement;
    var theme = window.localStorage.getItem("lumora:theme");
    if (theme === "light" || theme === "dark") {
      root.setAttribute("data-theme", theme);
    }
    var lang = window.localStorage.getItem("lumora:lang");
    if (lang === "ar" || lang === "en") {
      root.lang = lang;
      root.dir = lang === "ar" ? "rtl" : "ltr";
    }
  } catch {
    /* storage blocked: keep the defaults (dark, English) */
  }
})();
