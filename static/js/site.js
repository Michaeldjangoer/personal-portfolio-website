(function () {
  "use strict";

  function init() {
    initHeader();
    initNav();
    initVideoThumbs();
    initLightbox();
  }

  /* Header hairline on scroll -------------------------------------------- */
  function initHeader() {
    var header = document.querySelector("[data-site-header]");
    if (!header) {
      return;
    }
    var update = function () {
      header.classList.toggle("is-scrolled", window.scrollY > 8);
    };
    update();
    window.addEventListener("scroll", update, { passive: true });
  }

  /* Mobile navigation ----------------------------------------------------- */
  function initNav() {
    var header = document.querySelector("[data-site-header]");
    var toggle = document.querySelector("[data-nav-toggle]");
    var nav = document.getElementById("site-nav");
    var label = document.querySelector("[data-nav-label]");
    if (!header || !toggle || !nav) {
      return;
    }

    function setOpen(open) {
      header.classList.toggle("nav-open", open);
      toggle.setAttribute("aria-expanded", String(open));
      if (label) {
        label.textContent = open ? "Close" : "Menu";
      }
    }

    toggle.addEventListener("click", function () {
      setOpen(!header.classList.contains("nav-open"));
    });

    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) {
        setOpen(false);
      }
    });

    document.addEventListener("click", function (event) {
      if (
        header.classList.contains("nav-open") &&
        !header.contains(event.target)
      ) {
        setOpen(false);
      }
    });

    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape" && header.classList.contains("nav-open")) {
        setOpen(false);
        toggle.focus();
      }
    });

    window.addEventListener("resize", function () {
      if (window.innerWidth > 900) {
        setOpen(false);
      }
    });
  }

  /* Hide broken remote video thumbnails ---------------------------------- */
  function initVideoThumbs() {
    var thumbs = document.querySelectorAll("img[data-video-thumb]");
    Array.prototype.forEach.call(thumbs, function (image) {
      var hide = function () {
        image.classList.add("is-missing");
      };
      if (image.complete && image.naturalWidth === 0) {
        hide();
      }
      image.addEventListener("error", hide);
    });
  }

  /* Lightbox -------------------------------------------------------------- */
  function initLightbox() {
    var dialog = document.getElementById("lightbox");
    if (!dialog) {
      return;
    }

    var image = dialog.querySelector("[data-lightbox-image]");
    var title = dialog.querySelector("[data-lightbox-title]");
    var description = dialog.querySelector("[data-lightbox-description]");
    var category = dialog.querySelector("[data-lightbox-category]");
    var software = dialog.querySelector("[data-lightbox-software]");
    var counter = dialog.querySelector("[data-lightbox-counter]");
    var prevButton = dialog.querySelector("[data-lightbox-prev]");
    var nextButton = dialog.querySelector("[data-lightbox-next]");
    var closeButton = dialog.querySelector("[data-lightbox-close]");
    var copyButton = dialog.querySelector("[data-lightbox-copy]");
    var copyLabel = dialog.querySelector("[data-lightbox-copy-label]");
    var copyStatus = dialog.querySelector("[data-lightbox-copy-status]");
    var galleryLink = dialog.querySelector("[data-lightbox-gallery-link]");
    var galleryBaseUrl = galleryLink ? galleryLink.getAttribute("href") : "/gallery/";

    var state = {
      sourceId: "",
      payloads: [],
      triggers: [],
      position: 0,
    };
    var copyTimer = null;

    function readPayloads(sourceId) {
      var node = document.getElementById(sourceId);
      if (!node) {
        return [];
      }
      try {
        var parsed = JSON.parse(node.textContent);
        return Array.isArray(parsed) ? parsed : [];
      } catch (error) {
        return [];
      }
    }

    function visibleTriggers(sourceId) {
      var selector =
        '[data-lightbox-trigger][data-source="' + sourceId + '"]';
      return Array.prototype.slice
        .call(document.querySelectorAll(selector))
        .filter(function (trigger) {
          return !trigger.closest("[hidden]");
        });
    }

    function currentPayload() {
      var trigger = state.triggers[state.position];
      if (!trigger) {
        return null;
      }
      return state.payloads[Number(trigger.getAttribute("data-index"))] || null;
    }

    function syncGalleryUrl(payload) {
      if (state.sourceId !== "gallery-data") {
        return;
      }
      var url = new URL(window.location.href);
      if (payload) {
        url.searchParams.set("frame", payload.slug);
      } else {
        url.searchParams.delete("frame");
      }
      window.history.replaceState(null, "", url.pathname + url.search);
    }

    function resetCopy() {
      if (copyTimer) {
        window.clearTimeout(copyTimer);
        copyTimer = null;
      }
      if (copyLabel) {
        copyLabel.textContent = "Copy link";
      }
      if (copyStatus) {
        copyStatus.textContent = "";
      }
    }

    function render() {
      var payload = currentPayload();
      if (!payload) {
        return;
      }

      image.src = payload.src;
      image.alt = payload.alt || payload.title || "";
      title.textContent = payload.title || "";
      description.textContent = payload.description || "";
      category.textContent = payload.category || "";
      software.textContent = payload.software
        ? "Tools: " + payload.software
        : "";
      counter.textContent =
        String(state.position + 1) + " / " + String(state.triggers.length);

      var multiple = state.triggers.length > 1;
      prevButton.hidden = !multiple;
      nextButton.hidden = !multiple;
      if (galleryLink) {
        galleryLink.href = payload.url || galleryBaseUrl;
      }

      resetCopy();
      syncGalleryUrl(payload);
    }

    function step(direction) {
      if (state.triggers.length < 2) {
        return;
      }
      state.position =
        (state.position + direction + state.triggers.length) %
        state.triggers.length;
      render();
    }

    function openTrigger(trigger) {
      if (!trigger) {
        return;
      }
      var sourceId = trigger.getAttribute("data-source");
      var payloads = readPayloads(sourceId);
      var triggers = visibleTriggers(sourceId);
      var position = triggers.indexOf(trigger);
      if (position < 0 || !payloads.length) {
        return;
      }

      state.sourceId = sourceId;
      state.payloads = payloads;
      state.triggers = triggers;
      state.position = position;

      render();
      if (!dialog.open) {
        if (typeof dialog.showModal === "function") {
          dialog.showModal();
        } else {
          dialog.setAttribute("open", "");
        }
        document.documentElement.classList.add("lightbox-open");
        window.requestAnimationFrame(function () {
          closeButton.focus({ preventScroll: true });
        });
      }
    }

    function close() {
      if (typeof dialog.close === "function") {
        dialog.close();
      } else {
        dialog.removeAttribute("open");
        handleClosed();
      }
    }

    function handleClosed() {
      document.documentElement.classList.remove("lightbox-open");
      syncGalleryUrl(null);
      resetCopy();
    }

    function openBySlug(sourceId, slug) {
      if (!slug) {
        return false;
      }
      var payloads = readPayloads(sourceId);
      var payloadIndex = -1;
      payloads.forEach(function (item, index) {
        if (item.slug === slug) {
          payloadIndex = index;
        }
      });
      if (payloadIndex < 0) {
        return false;
      }
      var triggers = visibleTriggers(sourceId);
      var trigger = triggers.find(function (item) {
        return Number(item.getAttribute("data-index")) === payloadIndex;
      });
      if (!trigger) {
        return false;
      }
      openTrigger(trigger);
      return true;
    }

    function copyLink() {
      var payload = currentPayload();
      if (!payload) {
        return;
      }
      var absoluteUrl = new URL(
        payload.url || galleryBaseUrl,
        window.location.origin
      ).href;

      function confirmCopy() {
        if (copyLabel) {
          copyLabel.textContent = "Link copied";
        }
        if (copyStatus) {
          copyStatus.textContent = "Link copied to clipboard.";
        }
        if (copyTimer) {
          window.clearTimeout(copyTimer);
        }
        copyTimer = window.setTimeout(resetCopy, 2400);
      }

      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(absoluteUrl).then(confirmCopy, function () {
          fallbackCopy(absoluteUrl, confirmCopy);
        });
      } else {
        fallbackCopy(absoluteUrl, confirmCopy);
      }
    }

    function fallbackCopy(text, onSuccess) {
      var field = document.createElement("textarea");
      field.value = text;
      field.setAttribute("readonly", "");
      field.style.position = "fixed";
      field.style.opacity = "0";
      document.body.appendChild(field);
      field.select();
      try {
        if (document.execCommand("copy")) {
          onSuccess();
        }
      } catch (error) {
        if (copyStatus) {
          copyStatus.textContent = "Copy failed. Use the address bar instead.";
        }
      }
      field.remove();
    }

    document.addEventListener("click", function (event) {
      var trigger = event.target.closest("[data-lightbox-trigger]");
      if (trigger) {
        event.preventDefault();
        openTrigger(trigger);
      }
    });

    closeButton.addEventListener("click", close);
    prevButton.addEventListener("click", function () {
      step(-1);
    });
    nextButton.addEventListener("click", function () {
      step(1);
    });
    copyButton.addEventListener("click", copyLink);

    dialog.addEventListener("click", function (event) {
      if (event.target === dialog) {
        close();
      }
    });

    dialog.addEventListener("keydown", function (event) {
      if (event.key === "ArrowLeft") {
        event.preventDefault();
        step(-1);
      } else if (event.key === "ArrowRight") {
        event.preventDefault();
        step(1);
      }
    });

    dialog.addEventListener("close", handleClosed);

    window.Portfolio = {
      openLightboxBySlug: openBySlug,
      openLightboxByTrigger: openTrigger,
      closeLightbox: close,
    };
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
