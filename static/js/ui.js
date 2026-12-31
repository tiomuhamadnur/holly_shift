/* Shell interactions: live WIB clock, sidebar collapse, tooltips, searchable selects. */
(() => {
  const root = document.documentElement;

  function initClock() {
    const el = document.querySelector("[data-live-clock]");
    if (!el) return;
    const fmt = new Intl.DateTimeFormat("id-ID", {
      timeZone: "Asia/Jakarta",
      weekday: "short",
      day: "2-digit",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      hour12: false,
    });
    const tick = () => { el.textContent = `${fmt.format(new Date())} WIB`; };
    tick();
    window.setInterval(tick, 1000);
  }

  function initSidebar() {
    const saved = window.sessionStorage.getItem("holly-sidebar");
    if (saved === "collapsed") root.dataset.sidebar = "collapsed";
    document.querySelectorAll("[data-sidebar-toggle]").forEach((button) => {
      button.addEventListener("click", () => {
        const collapsed = root.dataset.sidebar === "collapsed";
        if (collapsed) delete root.dataset.sidebar;
        else root.dataset.sidebar = "collapsed";
        window.sessionStorage.setItem("holly-sidebar", collapsed ? "open" : "collapsed");
      });
    });
  }

  function tooltipLabel(el) {
    return el.dataset.tooltip || el.getAttribute("aria-label") || el.getAttribute("title") ||
      (el.textContent || "").trim().replace(/\s+/g, " ").slice(0, 80);
  }

  function initTooltips(scope = document) {
    scope.querySelectorAll("button, a.btn, [role='button'], summary.btn").forEach((el) => {
      const label = tooltipLabel(el);
      if (!label) return;
      el.dataset.tooltip = label;
      el.removeAttribute("title");
    });
  }

  function closeDetailsOnOutside() {
    document.addEventListener("click", (event) => {
      document.querySelectorAll("details.dropdown[open]").forEach((details) => {
        if (!details.contains(event.target)) details.removeAttribute("open");
      });
    });
    document.addEventListener("keydown", (event) => {
      if (event.key !== "Escape") return;
      document.querySelectorAll("details.dropdown[open]").forEach((d) => d.removeAttribute("open"));
    });
  }

  function enhanceSelect(select) {
    if (select.dataset.searchEnhanced || select.dataset.noSearch !== undefined) return;
    select.dataset.searchEnhanced = "true";

    if (select.multiple || select.size > 1) {
      const filter = document.createElement("input");
      filter.type = "search";
      filter.className = "input input-bordered mb-2 w-full";
      filter.placeholder = "Type to filter options…";
      filter.setAttribute("aria-label", "Filter options");
      select.parentNode.insertBefore(filter, select);
      filter.addEventListener("input", () => {
        const query = filter.value.trim().toLowerCase();
        Array.from(select.options).forEach((option) => {
          option.hidden = Boolean(query) && !option.text.toLowerCase().includes(query);
        });
      });
      return;
    }

    const wrapper = document.createElement("div");
    wrapper.className = "search-select";
    const input = document.createElement("input");
    input.type = "text";
    input.className = `${select.className} search-select__input`;
    input.setAttribute("role", "combobox");
    input.setAttribute("aria-autocomplete", "list");
    input.setAttribute("aria-expanded", "false");
    input.autocomplete = "off";
    const list = document.createElement("div");
    list.className = "search-select__list hidden";
    list.setAttribute("role", "listbox");
    wrapper.append(input, list);
    select.classList.add("hidden");
    select.parentNode.insertBefore(wrapper, select);
    wrapper.appendChild(select);

    const options = Array.from(select.options).map((o) => ({ value: o.value, label: o.text }));
    const syncInput = () => {
      const selected = select.options[select.selectedIndex];
      input.value = selected ? selected.text : "";
    };
    const choose = (option) => {
      select.value = option.value;
      select.dispatchEvent(new Event("change", { bubbles: true }));
      syncInput();
      list.classList.add("hidden");
      input.setAttribute("aria-expanded", "false");
    };
    const render = (query = "") => {
      const q = query.trim().toLowerCase();
      list.replaceChildren();
      const matches = options.filter((o) => o.label.toLowerCase().includes(q)).slice(0, 100);
      matches.forEach((option) => {
        const item = document.createElement("button");
        item.type = "button";
        item.className = "search-select__option";
        item.setAttribute("role", "option");
        item.setAttribute("aria-selected", String(option.value === select.value));
        item.textContent = option.label;
        item.addEventListener("click", () => choose(option));
        list.appendChild(item);
      });
      if (!matches.length) {
        const empty = document.createElement("div");
        empty.className = "px-3 py-2 text-sm text-base-content/55";
        empty.textContent = input.dataset.emptyText || "No results";
        list.appendChild(empty);
      }
      list.classList.remove("hidden");
      input.setAttribute("aria-expanded", "true");
    };

    syncInput();
    input.addEventListener("focus", () => { input.select(); render(""); });
    input.addEventListener("input", () => render(input.value));
    input.addEventListener("keydown", (event) => {
      if (event.key === "Escape") { list.classList.add("hidden"); syncInput(); }
      if (event.key === "Enter") {
        const first = list.querySelector(".search-select__option");
        if (first && !list.classList.contains("hidden")) { event.preventDefault(); first.click(); }
      }
    });
    document.addEventListener("click", (event) => {
      if (!wrapper.contains(event.target)) { list.classList.add("hidden"); syncInput(); }
    });
    input.dataset.emptyText = wrapper.dataset.emptyText || "No results";
  }

  function initSearchSelects(scope = document) {
    scope.querySelectorAll("select").forEach(enhanceSelect);
  }

  document.addEventListener("DOMContentLoaded", () => {
    initClock();
    initSidebar();
    initTooltips();
    closeDetailsOnOutside();
    initSearchSelects();
  });
  document.body?.addEventListener("htmx:afterSwap", (event) => {
    initTooltips(event.target);
    initSearchSelects(event.target);
  });

  window.HollyUI = { initTooltips, initSearchSelects };
})();
