/* IEMS core front-end behaviour: theme toggle, mobile sidebar, DataTables,
   SweetAlert delete-confirmations, and the page-load spinner. */
(function () {
  "use strict";

  // ---------- Theme (light / dark) ----------
  const root = document.documentElement;
  const THEME_KEY = "iems-theme";

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    const icon = document.getElementById("themeIcon");
    if (icon) {
      icon.classList.remove("fa-moon", "fa-sun");
      icon.classList.add(theme === "dark" ? "fa-sun" : "fa-moon");
    }
  }

  const savedTheme = localStorage.getItem(THEME_KEY) || "light";
  applyTheme(savedTheme);

  document.addEventListener("DOMContentLoaded", function () {
    const toggleBtn = document.getElementById("themeToggle");
    if (toggleBtn) {
      toggleBtn.addEventListener("click", function () {
        const current = root.getAttribute("data-theme") === "dark" ? "dark" : "light";
        const next = current === "dark" ? "light" : "dark";
        applyTheme(next);
        localStorage.setItem(THEME_KEY, next);
      });
    }

    // ---------- Mobile sidebar ----------
    const sidebar = document.querySelector(".sidebar");
    const sidebarToggle = document.getElementById("sidebarToggle");
    if (sidebarToggle && sidebar) {
      sidebarToggle.addEventListener("click", function () {
        sidebar.classList.toggle("show");
      });
      document.addEventListener("click", function (e) {
        if (window.innerWidth <= 991 && sidebar.classList.contains("show")) {
          if (!sidebar.contains(e.target) && e.target !== sidebarToggle) {
            sidebar.classList.remove("show");
          }
        }
      });
    }

    // ---------- Page loader ----------
    const loader = document.getElementById("pageLoader");
    if (loader) {
      window.setTimeout(function () {
        loader.style.opacity = "0";
        window.setTimeout(function () { loader.style.display = "none"; }, 300);
      }, 150);
    }

    // ---------- DataTables ----------
    if (window.jQuery && jQuery.fn.DataTable) {
      jQuery(".data-table").each(function () {
        jQuery(this).DataTable({
          pageLength: 10,
          lengthMenu: [10, 25, 50, 100],
          language: { search: "", searchPlaceholder: "Search..." },
        });
      });
    }

    // ---------- SweetAlert delete confirmation ----------
    document.querySelectorAll("form.confirm-delete").forEach(function (form) {
      form.addEventListener("submit", function (e) {
        if (form.dataset.confirmed === "true") return;
        e.preventDefault();
        const itemName = form.dataset.itemName || "this record";
        Swal.fire({
          title: "Are you sure?",
          text: "This will permanently delete " + itemName + ". This action cannot be undone.",
          icon: "warning",
          showCancelButton: true,
          confirmButtonColor: "#E5484D",
          cancelButtonColor: "#64748B",
          confirmButtonText: "Yes, delete it",
        }).then(function (result) {
          if (result.isConfirmed) {
            form.dataset.confirmed = "true";
            form.submit();
          }
        });
      });
    });

    // ---------- Approve / Reject SweetAlert prompts ----------
    document.querySelectorAll("form.confirm-approve").forEach(function (form) {
      form.addEventListener("submit", function (e) {
        if (form.dataset.confirmed === "true") return;
        e.preventDefault();
        Swal.fire({
          title: "Approve this request?",
          input: "text",
          inputPlaceholder: "Optional note",
          showCancelButton: true,
          confirmButtonColor: "#1F9D55",
          confirmButtonText: "Approve",
        }).then(function (result) {
          if (result.isConfirmed) {
            const noteField = form.querySelector('[name="review_note"]');
            if (noteField) noteField.value = result.value || "";
            form.dataset.confirmed = "true";
            form.submit();
          }
        });
      });
    });

    document.querySelectorAll("form.confirm-reject").forEach(function (form) {
      form.addEventListener("submit", function (e) {
        if (form.dataset.confirmed === "true") return;
        e.preventDefault();
        Swal.fire({
          title: "Reject this request?",
          input: "text",
          inputPlaceholder: "Reason for rejection",
          showCancelButton: true,
          confirmButtonColor: "#E5484D",
          confirmButtonText: "Reject",
        }).then(function (result) {
          if (result.isConfirmed) {
            const noteField = form.querySelector('[name="review_note"]');
            if (noteField) noteField.value = result.value || "";
            form.dataset.confirmed = "true";
            form.submit();
          }
        });
      });
    });

    // ---------- Auto-dismiss Django messages as toasts ----------
    document.querySelectorAll("[data-django-message]").forEach(function (el) {
      const level = el.dataset.level || "info";
      Swal.fire({
        toast: true,
        position: "top-end",
        icon: level === "danger" ? "error" : level,
        title: el.dataset.text,
        showConfirmButton: false,
        timer: 3500,
        timerProgressBar: true,
      });
    });
  });
})();
