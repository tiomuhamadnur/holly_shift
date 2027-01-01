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

  function enhanceMultiSelect(select) {
    const wrapper = document.createElement("div");
    wrapper.className = "search-select multi-select";

    const control = document.createElement("div");
    control.className = "multi-select__control";

    const input = document.createElement("input");
    input.type = "text";
    input.className = "multi-select__input";
    input.placeholder = select.dataset.placeholder || "Type to search and select…";
    input.setAttribute("role", "combobox");
    input.setAttribute("aria-autocomplete", "list");
    input.setAttribute("aria-expanded", "false");
    input.autocomplete = "off";

    const list = document.createElement("div");
    list.className = "search-select__list hidden";
    list.setAttribute("role", "listbox");

    control.appendChild(input);
    wrapper.append(control, list);
    select.classList.add("hidden");
    select.setAttribute("aria-hidden", "true");
    select.parentNode.insertBefore(wrapper, select);
    wrapper.appendChild(select);

    const options = Array.from(select.options);
    let activeIndex = -1;

    const getMatches = (query = "") => {
      const q = query.trim().toLowerCase();
      return options
        .filter((opt) => !opt.selected && (!q || opt.text.toLowerCase().includes(q)))
        .slice(0, 100);
    };

    const syncChips = () => {
      control.querySelectorAll(".multi-select__chip").forEach((el) => el.remove());
      options
        .filter((opt) => opt.selected)
        .forEach((opt) => {
          const chip = document.createElement("span");
          chip.className = "multi-select__chip";
          chip.textContent = opt.text;

          const removeBtn = document.createElement("button");
          removeBtn.type = "button";
          removeBtn.className = "multi-select__remove";
          removeBtn.setAttribute("aria-label", `Remove ${opt.text}`);
          removeBtn.textContent = "×";
          removeBtn.addEventListener("mousedown", (e) => e.preventDefault());
          removeBtn.addEventListener("click", (e) => {
            e.stopPropagation();
            opt.selected = false;
            select.dispatchEvent(new Event("change", { bubbles: true }));
            syncChips();
            renderList(input.value);
            input.focus();
          });

          chip.appendChild(removeBtn);
          control.insertBefore(chip, input);
        });
      input.placeholder = options.some((opt) => opt.selected)
        ? ""
        : select.dataset.placeholder || "Type to search and select…";
    };

    const closeList = () => {
      list.classList.add("hidden");
      input.setAttribute("aria-expanded", "false");
      activeIndex = -1;
    };

    const selectOption = (opt) => {
      opt.selected = true;
      select.dispatchEvent(new Event("change", { bubbles: true }));
      input.value = "";
      syncChips();
      renderList("");
      input.focus();
    };

    const updateHighlight = () => {
      const items = list.querySelectorAll(".search-select__option");
      items.forEach((btn, idx) => {
        btn.setAttribute("aria-selected", String(idx === activeIndex));
        if (idx === activeIndex) btn.scrollIntoView({ block: "nearest" });
      });
    };

    const renderList = (query = "") => {
      list.replaceChildren();
      const matches = getMatches(query);
      activeIndex = matches.length ? 0 : -1;
      matches.forEach((opt, idx) => {
        const item = document.createElement("button");
        item.type = "button";
        item.className = "search-select__option";
        item.setAttribute("role", "option");
        item.setAttribute("aria-selected", String(idx === 0));
        item.textContent = opt.text;
        item.addEventListener("mousedown", (e) => e.preventDefault());
        item.addEventListener("click", () => selectOption(opt));
        list.appendChild(item);
      });
      if (!matches.length) {
        const empty = document.createElement("div");
        empty.className = "px-3 py-2 text-sm text-base-content/55";
        empty.textContent = options.every((opt) => opt.selected)
          ? "All options selected"
          : "No matching options";
        list.appendChild(empty);
      }
      list.classList.remove("hidden");
      input.setAttribute("aria-expanded", "true");
    };

    syncChips();
    control.addEventListener("click", () => input.focus());
    input.addEventListener("focus", () => renderList(input.value));
    input.addEventListener("input", () => renderList(input.value));
    input.addEventListener("keydown", (event) => {
      const items = list.querySelectorAll(".search-select__option");
      if (event.key === "ArrowDown") {
        event.preventDefault();
        if (list.classList.contains("hidden")) { renderList(input.value); return; }
        if (items.length) {
          activeIndex = (activeIndex + 1) % items.length;
          updateHighlight();
        }
      } else if (event.key === "ArrowUp") {
        event.preventDefault();
        if (items.length) {
          activeIndex = (activeIndex - 1 + items.length) % items.length;
          updateHighlight();
        }
      } else if (event.key === "Enter") {
        if (!list.classList.contains("hidden") && items.length) {
          event.preventDefault();
          const target = items[activeIndex >= 0 ? activeIndex : 0];
          if (target) target.click();
        }
      } else if (event.key === "Backspace" && !input.value) {
        const selected = options.filter((opt) => opt.selected);
        if (selected.length) {
          selected[selected.length - 1].selected = false;
          select.dispatchEvent(new Event("change", { bubbles: true }));
          syncChips();
          renderList("");
        }
      } else if (event.key === "Escape") {
        closeList();
      }
    });
    document.addEventListener("click", (event) => {
      if (!wrapper.contains(event.target)) closeList();
    });
  }

  function enhanceSelect(select) {
    if (select.dataset.searchEnhanced || select.dataset.noSearch !== undefined) return;
    select.dataset.searchEnhanced = "true";

    if (select.multiple || select.size > 1) {
      enhanceMultiSelect(select);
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
