(() => {
  const root = document.documentElement;
  const preference = root.dataset.themePreference || "system";
  const lightQuery = window.matchMedia("(prefers-color-scheme: light)");

  const applyTheme = (mode) => {
    root.dataset.theme = mode === "light" ? "holly-light" : "holly";
    document.querySelectorAll("[data-theme-icon='sun']").forEach((el) => {
      el.classList.toggle("hidden", mode === "light");
    });
    document.querySelectorAll("[data-theme-icon='moon']").forEach((el) => {
      el.classList.toggle("hidden", mode !== "light");
    });
  };

  const resolveInitial = () => {
    const saved = window.sessionStorage.getItem("holly-theme");
    if (saved === "light" || saved === "dark") return saved;
    if (preference === "light" || preference === "dark") return preference;
    return lightQuery.matches ? "light" : "dark";
  };

  applyTheme(resolveInitial());

  lightQuery.addEventListener("change", () => {
    if (!window.sessionStorage.getItem("holly-theme") && preference === "system") {
      applyTheme(lightQuery.matches ? "light" : "dark");
    }
  });

  document.addEventListener("click", (event) => {
    const toggle = event.target.closest("[data-theme-toggle]");
    if (!toggle) return;
    const next = root.dataset.theme === "holly-light" ? "dark" : "light";
    window.sessionStorage.setItem("holly-theme", next);
    applyTheme(next);
  });
})();
