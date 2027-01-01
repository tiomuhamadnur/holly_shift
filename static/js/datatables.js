/* DataTables 2.3.4 + Responsive 3.0.6, server-side where marked (DEC-23). */
(() => {
  if (window.jQuery && window.jQuery.fn && window.jQuery.fn.dataTable) {
    window.jQuery.fn.dataTable.ext.errMode = "console";
  }

  function rowToCells(rowHtml) {
    const doc = new DOMParser().parseFromString(`<table><tbody>${rowHtml}</tbody></table>`, "text/html");
    const row = doc.querySelector("tr");
    return row ? Array.from(row.children).map((cell) => cell.innerHTML.trim()) : [];
  }

  function filterParams(table) {
    const params = {};
    const section = table.closest(".glass-card, .card, section, main") || document;
    section.querySelectorAll("form[role='search'] input, form[role='search'] select").forEach((field) => {
      if (!field.name || field.name === "q") return;
      if (field.value) params[field.name] = field.value;
    });
    return params;
  }

  function cleanPlaceholder(table) {
    const body = table.tBodies[0];
    if (!body) return;
    Array.from(body.rows).forEach((row) => {
      if (row.cells.length === 1 && row.cells[0].hasAttribute("colspan")) row.remove();
    });
  }

  function initTable(table) {
    if (table.dataset.datatableReady || table.dataset.noDatatable !== undefined) return;
    if (!window.jQuery || !window.jQuery.fn || !window.jQuery.fn.DataTable) return;
    table.dataset.datatableReady = "true";
    const serverSide = table.dataset.serverSide === "true";
    cleanPlaceholder(table);
    table.closest(".overflow-x-auto")?.classList.add("datatable-shell");

    const nonOrderableTargets = [];
    const headerCells = table.tHead?.rows[0]?.cells || [];
    Array.from(headerCells).forEach((th, index) => {
      if (th.classList.contains("text-right") || th.dataset.orderable === "false") {
        nonOrderableTargets.push(index);
      }
    });

    const config = {
      pageLength: 25,
      lengthMenu: [[10, 25, 50, 100], [10, 25, 50, 100]],
      responsive: true,
      autoWidth: false,
      order: [],
      columnDefs: nonOrderableTargets.length ? [{ orderable: false, targets: nonOrderableTargets }] : [],
      stateSave: false,
      deferRender: true,
      layout: {
        topStart: "pageLength",
        topEnd: serverSide ? null : "search",
        bottomStart: "info",
        bottomEnd: "paging",
      },
      language: {
        search: "",
        searchPlaceholder: "Search records…",
        lengthMenu: "Show _MENU_",
        info: "_START_–_END_ of _TOTAL_",
        infoEmpty: "0 entries",
        infoFiltered: "(from _MAX_)",
        emptyTable: "No data available",
        zeroRecords: "No matching records found",
        processing: "Loading…",
        paginate: { first: "«", last: "»", previous: "‹", next: "›" },
      },
    };

    if (serverSide) {
      config.serverSide = true;
      config.processing = true;
      config.searching = true;
      config.ordering = true;
      if (table.tBodies[0]) table.tBodies[0].innerHTML = "";
      config.ajax = {
        url: window.location.pathname,
        data: (params) => Object.assign(params, filterParams(table), { datatables: "1" }),
        dataSrc: (json) => (json.data || []).map(rowToCells),
        error: () => {},
      };
    }

    const dt = window.jQuery(table).DataTable(config);
    table.hollyDataTable = dt;

    if (serverSide) {
      const section = table.closest(".glass-card, .card, section, main") || document;
      section.querySelectorAll("nav[aria-label='Pagination']").forEach((nav) => nav.classList.add("hidden"));
      section.querySelectorAll("form[role='search']").forEach((form) => {
        form.addEventListener("submit", (event) => {
          event.preventDefault();
          dt.ajax.reload();
        });
        form.querySelectorAll("select").forEach((select) => {
          select.addEventListener("change", () => dt.ajax.reload());
        });
      });
    }

    table.addEventListener("click", () => window.HollyUI?.initTooltips(table));
    table.addEventListener("draw.dt", () => window.HollyUI?.initTooltips(table));
  }

  function initDataTables(root = document) {
    (root.querySelectorAll ? root : document).querySelectorAll("table.table").forEach(initTable);
  }

  window.HollyUI = window.HollyUI || {};
  window.HollyUI.initDataTables = initDataTables;

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => initDataTables(document));
  } else {
    initDataTables(document);
  }
})();
