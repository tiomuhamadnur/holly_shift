(() => {
  const modalButton = document.querySelector("[data-open-modal]");
  if (modalButton) {
    const modal = document.getElementById(modalButton.dataset.openModal);
    modalButton.addEventListener("click", () => modal?.showModal());
  }

  const toastButton = document.querySelector("[data-toggle-toast]");
  const toast = document.getElementById("demo-toast");
  if (toastButton && toast) {
    toastButton.addEventListener("click", () => {
      toast.classList.remove("hidden");
      window.setTimeout(() => toast.classList.add("hidden"), 3000);
    });
  }
})();
