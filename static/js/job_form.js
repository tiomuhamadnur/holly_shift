/* Job form assignee UX: on-roster toggle, live roster preview, team quick-select. */
(function () {
  "use strict";

  var section = document.getElementById("job-assignees-section");
  if (!section) return;

  var useRosterToggle = document.getElementById("id_use_roster");
  var rosterPanel = document.getElementById("roster-assignee-panel");
  var manualPanel = document.getElementById("manual-assignee-panel");
  var workDateInput = document.getElementById("id_work_date");
  var shiftSelect = document.getElementById("id_shift");
  var teamSelect = document.getElementById("id_team_quick_select");
  var selectTeamBtn = document.getElementById("btn-select-team");
  var clearTeamBtn = document.getElementById("btn-clear-team");
  var searchInput = document.getElementById("id_assignee_search");
  var countEl = document.getElementById("manual-selected-count");

  var previewUrl = section.dataset.previewUrl || "";
  var emptyMsg = section.dataset.emptyMsg || "";
  var rosterLinkLabel = section.dataset.rosterLinkLabel || "Open Roster";
  var loadingMsg = section.dataset.loadingMsg || "Loading…";
  var errorMsg = section.dataset.errorMsg || "Failed to load roster.";
  var countLabel = section.dataset.countLabel || "selected";

  function getRows() {
    return Array.prototype.slice.call(
      section.querySelectorAll("[data-person-row]")
    );
  }

  function updateSelectedCount() {
    if (!countEl) return;
    var checked = section.querySelectorAll('input[name="assignees"]:checked').length;
    countEl.textContent = checked + " " + countLabel;
  }

  function toggleMode() {
    var onRoster = Boolean(useRosterToggle && useRosterToggle.checked);
    if (rosterPanel) rosterPanel.classList.toggle("hidden", !onRoster);
    if (manualPanel) manualPanel.classList.toggle("hidden", onRoster);
  }

  function clearEl(el) {
    while (el.firstChild) el.removeChild(el.firstChild);
  }

  function renderEmptyRoster(rosterUrl) {
    clearEl(rosterPanel);
    var alertBox = document.createElement("div");
    alertBox.setAttribute("role", "alert");
    alertBox.className = "alert alert-warning flex-wrap items-center justify-between gap-2";

    var span = document.createElement("span");
    span.className = "text-sm";
    span.textContent = emptyMsg;
    alertBox.appendChild(span);

    if (rosterUrl) {
      var link = document.createElement("a");
      link.href = rosterUrl;
      link.className = "btn btn-sm btn-outline min-h-9";
      link.textContent = rosterLinkLabel;
      alertBox.appendChild(link);
    }
    rosterPanel.appendChild(alertBox);
  }

  function renderRosterPreview(data) {
    var people = data.personnel || [];
    if (!people.length) {
      renderEmptyRoster(data.roster_url);
      return;
    }

    clearEl(rosterPanel);
    var header = document.createElement("div");
    header.className = "flex items-center justify-between text-xs text-base-content/70";

    var summary = document.createElement("span");
    summary.textContent = people.length + " on-roster personnel for shift " + (data.shift_code || "");
    header.appendChild(summary);

    if (data.roster_url) {
      var link = document.createElement("a");
      link.href = data.roster_url;
      link.className = "link link-primary";
      link.textContent = rosterLinkLabel;
      header.appendChild(link);
    }
    rosterPanel.appendChild(header);

    var list = document.createElement("div");
    list.className = "flex flex-wrap gap-2 rounded-xl border border-base-300 bg-base-100 p-3";
    people.forEach(function (p) {
      var badge = document.createElement("span");
      badge.className = "badge badge-lg gap-1.5 border border-primary/30 bg-primary/10 text-base-content";

      var nameSpan = document.createElement("span");
      nameSpan.className = "font-medium";
      nameSpan.textContent = p.name;
      badge.appendChild(nameSpan);

      var codeSpan = document.createElement("span");
      codeSpan.className = "font-mono text-xs text-base-content/60";
      codeSpan.textContent = p.code;
      badge.appendChild(codeSpan);

      list.appendChild(badge);
    });
    rosterPanel.appendChild(list);
  }

  function fetchRosterPreview() {
    if (!previewUrl || !rosterPanel || !workDateInput || !shiftSelect) return;
    var workDate = workDateInput.value;
    var shiftId = shiftSelect.value;
    if (!workDate || !shiftId) return;

    clearEl(rosterPanel);
    var loading = document.createElement("div");
    loading.className = "text-xs text-base-content/60 py-2";
    loading.textContent = loadingMsg;
    rosterPanel.appendChild(loading);

    var url =
      previewUrl +
      "?work_date=" +
      encodeURIComponent(workDate) +
      "&shift=" +
      encodeURIComponent(shiftId);

    fetch(url, { headers: { Accept: "application/json" } })
      .then(function (resp) {
        if (!resp.ok) throw new Error("HTTP " + resp.status);
        return resp.json();
      })
      .then(renderRosterPreview)
      .catch(function () {
        clearEl(rosterPanel);
        var alertBox = document.createElement("div");
        alertBox.setAttribute("role", "alert");
        alertBox.className = "alert alert-error py-2 text-xs";
        alertBox.textContent = errorMsg;
        rosterPanel.appendChild(alertBox);
      });
  }

  function setTeamChecked(checked) {
    if (!teamSelect || !teamSelect.value) return;
    var teamId = teamSelect.value;
    getRows().forEach(function (row) {
      if (row.dataset.teamId === teamId) {
        var cb = row.querySelector('input[type="checkbox"]');
        if (cb) cb.checked = checked;
      }
    });
    updateSelectedCount();
  }

  function filterRows() {
    var query = (searchInput ? searchInput.value : "").trim().toLowerCase();
    getRows().forEach(function (row) {
      var haystack = row.dataset.search || "";
      row.classList.toggle("hidden", Boolean(query) && haystack.indexOf(query) === -1);
    });
  }

  if (useRosterToggle) useRosterToggle.addEventListener("change", toggleMode);
  if (workDateInput) workDateInput.addEventListener("change", fetchRosterPreview);
  if (shiftSelect) shiftSelect.addEventListener("change", fetchRosterPreview);
  if (selectTeamBtn) selectTeamBtn.addEventListener("click", function () { setTeamChecked(true); });
  if (clearTeamBtn) clearTeamBtn.addEventListener("click", function () { setTeamChecked(false); });
  if (searchInput) searchInput.addEventListener("input", filterRows);

  section.addEventListener("change", function (e) {
    if (e.target && e.target.name === "assignees") updateSelectedCount();
  });

  toggleMode();
  updateSelectedCount();
})();
