// Applies the saved theme before first paint (no flash). External file: no inline scripts (CSP).
(function () {
  try {
    var saved = window.localStorage.getItem("lumora:theme");
    if (saved === "light" || saved === "dark") {
      document.documentElement.setAttribute("data-theme", saved);
    }
  } catch {
    /* storage blocked: keep the default dark theme */
  }
})();
