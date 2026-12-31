/* DataTables 2.3.4 + Responsive 3.0.6, server-side where marked (DEC-23). */
(() => {
  function rowToCells(rowHtml) {
    const doc = new DOMParser().parseFromString(rowHtml, "text/html");
    const row = doc.querySelector("tr");
    return row ? Array.from(row.children).map((cell) => cell.innerHTML) : [];
  }

  function filterParams(table) {
    const params = {};
    const section = table.closest(".space-y-4, .space-y-6, main") || document;
    section.querySelectorAll("form[role='search'] input, form[role='search'] select").forEach((field) => {
      if (!field.name || field.name === "q") return;
      if (field.value) params[field.name] = field.value;
    });
    return params;
  }

  function initTable(table) {
    if (table.dataset.datatableReady || table.dataset.noDatatable !== undefined) return;
    table.dataset.datatableReady = "true";
    const serverSide = table.dataset.serverSide === "true";
    const config = {
      pageLength: 25,
      responsive: true,
      autoWidth: false,
      order: [],
      language: {
        search: "Search:",
        lengthMenu: "Show _MENU_ entries",
        info: "Showing _START_–_END_ of _TOTAL_ entries",
        infoEmpty: "No entries",
        emptyTable: table.dataset.emptyText || "No data available",
        processing: "Loading…",
        paginate: { previous: "Previous", next: "Next" },
      },
    };
    if (serverSide) {
      config.serverSide = true;
      config.processing = true;
      config.ajax = {
        url: window.location.pathname,
        data: (params) => Object.assign(params, filterParams(table), { datatables: "1" }),
        dataSrc: (json) => json.data.map(rowToCells),
      };
    }
    const dt = window.jQuery(table).DataTable(config);
    table.hollyDataTable = dt;

    if (serverSide) {
      const section = table.closest(".space-y-4, .space-y-6, main") || document;
      section.querySelectorAll("nav[aria-label='Pagination']").forEach((nav) => nav.classList.add("hidden"));
      section.querySelectorAll("form[role='search']").forEach((form) => {
        form.addEventListener("submit", (event) => {
          event.preventDefault();
          dt.ajax.reload();
        });
        form.querySelectorAll("select").forEach((select) => select.addEventListener("change", () => dt.ajax.reload()));
      });
    }
    table.addEventListener("click", () => window.HollyUI?.initTooltips(table));
  }

  document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("table.table").forEach(initTable);
  });
})();
