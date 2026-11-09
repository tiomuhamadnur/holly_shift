(() => {
  const root = document.documentElement;
  const preference = root.dataset.themePreference || "system";
  const lightQuery = window.matchMedia("(prefers-color-scheme: light)");

  const apply = () => {
    if (preference === "light" || preference === "dark") {
      root.dataset.theme = preference === "light" ? "holly-light" : "holly";
      return;
    }
    root.dataset.theme = lightQuery.matches ? "holly-light" : "holly";
  };

  apply();
  lightQuery.addEventListener("change", apply);
})();
