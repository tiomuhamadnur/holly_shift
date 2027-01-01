(() => {
  const feedback = document.getElementById("roster-feedback");

  const showFeedback = (message, kind = "info") => {
    if (!feedback) return;
    feedback.textContent = message;
    feedback.className = `alert alert-${kind}`;
  };

  const setTeamOpen = (group, open) => {
    if (!group) return;
    group.querySelectorAll("[data-team-member]").forEach((row) => {
      row.hidden = !open;
    });
    const toggle = group.querySelector("[data-team-toggle]");
    if (toggle) toggle.setAttribute("aria-expanded", String(open));
    const chevron = group.querySelector("[data-team-chevron]");
    if (chevron) chevron.classList.toggle("rotate-90", open);
  };

  const setAllTeams = (open) => {
    document.querySelectorAll("[data-team-group]").forEach((group) => {
      setTeamOpen(group, open);
    });
  };

  document.querySelectorAll("[data-team-toggle]").forEach((toggle) => {
    toggle.addEventListener("click", () => {
      const isOpen = toggle.getAttribute("aria-expanded") === "true";
      setTeamOpen(toggle.closest("[data-team-group]"), !isOpen);
    });
  });
  document.querySelectorAll("[data-team-expand-all]").forEach((button) => {
    button.addEventListener("click", () => setAllTeams(true));
  });
  document.querySelectorAll("[data-team-collapse-all]").forEach((button) => {
    button.addEventListener("click", () => setAllTeams(false));
  });

  document.querySelectorAll("[data-open-modal]").forEach((button) => {
    button.addEventListener("click", () => {
      const dialog = document.getElementById(button.dataset.openModal);
      if (dialog && typeof dialog.showModal === "function") {
        dialog.showModal();
      }
    });
  });

  document.querySelectorAll("[data-close-modal]").forEach((button) => {
    button.addEventListener("click", () => {
      const dialog = document.getElementById(button.dataset.closeModal);
      if (dialog && typeof dialog.close === "function") {
        dialog.close();
      }
    });
  });

  const selectAll = document.getElementById("bulk-select-all");
  if (selectAll) {
    selectAll.addEventListener("change", () => {
      document.querySelectorAll(".bulk-person-checkbox").forEach((box) => {
        box.checked = selectAll.checked;
      });
    });
  }

  document.querySelectorAll(".roster-shift-select").forEach((select) => {
    select.addEventListener("change", async () => {
      const form = select.closest("form");
      if (!form) return;
      const versionInput = form.querySelector(".roster-version-input");
      const formData = new FormData(form);
      select.disabled = true;

      try {
        const response = await fetch(form.action, {
          method: "POST",
          body: formData,
          headers: {
            Accept: "application/json",
            "X-Requested-With": "XMLHttpRequest",
          },
          credentials: "same-origin",
        });
        const payload = await response.json();

        if (response.status === 409 && payload.conflict) {
          select.value = payload.current_shift;
          select.dataset.currentShift = payload.current_shift;
          if (versionInput) versionInput.value = payload.current_version;
          showFeedback(payload.message, "warning");
          return;
        }
        if (!response.ok || !payload.ok) {
          select.value = select.dataset.currentShift || select.value;
          showFeedback("Failed to update roster cell.", "error");
          return;
        }

        select.dataset.currentShift = payload.shift;
        if (versionInput) versionInput.value = payload.version;
        select.className = select.className.replace(/roster-shift-(s1|s2|s3|oh|off)/g, "");
        select.classList.add(`roster-shift-${payload.shift.toLowerCase()}`);
        showFeedback(`Saved: ${payload.date} → ${payload.shift}`, "success");
      } catch (_err) {
        select.value = select.dataset.currentShift || select.value;
        showFeedback("Network error while saving roster cell.", "error");
      } finally {
        select.disabled = false;
      }
    });
  });
})();
