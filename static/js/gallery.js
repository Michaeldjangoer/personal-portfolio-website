(function () {
  "use strict";

  function initGallery() {
    var app = document.querySelector("[data-gallery-app]");
    if (!app) {
      return;
    }

    var chips = Array.prototype.slice.call(
      app.querySelectorAll(".filter-chip[data-filter]")
    );
    var cards = Array.prototype.slice.call(
      app.querySelectorAll(".gallery-card")
    );
    var emptyMessage = app.querySelector("[data-gallery-empty]");
    var validFilters = chips.map(function (chip) {
      return chip.getAttribute("data-filter");
    });

    function applyFilter(filter, options) {
      var settings = options || {};
      if (validFilters.indexOf(filter) === -1) {
        filter = "all";
      }

      chips.forEach(function (chip) {
        var active = chip.getAttribute("data-filter") === filter;
        chip.classList.toggle("is-active", active);
        chip.setAttribute("aria-pressed", String(active));
      });

      var visible = 0;
      cards.forEach(function (card) {
        var show =
          filter === "all" || card.getAttribute("data-category") === filter;
        card.hidden = !show;
        if (show) {
          visible += 1;
        }
      });

      if (emptyMessage) {
        emptyMessage.hidden = visible > 0;
      }

      if (settings.updateUrl) {
        var url = new URL(window.location.href);
        if (filter === "all") {
          url.searchParams.delete("category");
        } else {
          url.searchParams.set("category", filter);
        }
        url.searchParams.delete("frame");
        window.history.replaceState(null, "", url.pathname + url.search);
      }
    }

    chips.forEach(function (chip) {
      chip.addEventListener("click", function () {
        applyFilter(chip.getAttribute("data-filter"), { updateUrl: true });
      });
    });

    var params = new URLSearchParams(window.location.search);
    var initialCategory =
      app.getAttribute("data-initial-category") ||
      params.get("category") ||
      "all";
    var initialFrame =
      app.getAttribute("data-initial-frame") || params.get("frame") || "";

    applyFilter(initialCategory, { updateUrl: false });

    if (
      initialFrame &&
      window.Portfolio &&
      typeof window.Portfolio.openLightboxBySlug === "function"
    ) {
      var opened = window.Portfolio.openLightboxBySlug(
        "gallery-data",
        initialFrame
      );
      if (!opened) {
        applyFilter("all", { updateUrl: false });
        window.Portfolio.openLightboxBySlug("gallery-data", initialFrame);
      }
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initGallery);
  } else {
    initGallery();
  }
})();
