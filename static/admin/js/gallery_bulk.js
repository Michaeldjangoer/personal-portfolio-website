(function () {
  "use strict";

  var form = document.getElementById("bulk-upload-form");
  if (!form) {
    return;
  }

  var rowsContainer = document.getElementById("bulk-rows");
  var template = document.getElementById("empty-row-template");
  var picker = document.getElementById("bulk-file-picker");
  var dropzone = document.getElementById("bulk-dropzone");
  var addButton = document.getElementById("add-bulk-row");
  var prefix = rowsContainer.getAttribute("data-prefix") || "form";
  var totalInput = form.querySelector('[name="' + prefix + '-TOTAL_FORMS"]');
  var canDistribute = false;

  try {
    canDistribute = typeof DataTransfer !== "undefined";
  } catch (error) {
    canDistribute = false;
  }

  function getRows() {
    return Array.prototype.slice.call(
      rowsContainer.querySelectorAll("[data-bulk-row]")
    );
  }

  function renumber() {
    getRows().forEach(function (row, index) {
      var number = row.querySelector("[data-row-number]");
      if (number) {
        number.textContent = String(index + 1);
      }
    });
  }

  function titleFromFilename(filename) {
    return String(filename || "")
      .replace(/\.[^.]+$/, "")
      .replace(/[_-]+/g, " ")
      .replace(/\s+/g, " ")
      .trim()
      .replace(/\b\w/g, function (letter) {
        return letter.toUpperCase();
      });
  }

  function showPreview(row, file) {
    var preview = row.querySelector("[data-row-preview]");
    if (!preview || !file) {
      return;
    }
    var image = preview.querySelector("img");
    if (!image) {
      image = document.createElement("img");
      image.alt = "";
      preview.innerHTML = "";
      preview.appendChild(image);
    }
    if (preview.dataset.objectUrl) {
      URL.revokeObjectURL(preview.dataset.objectUrl);
    }
    var url = URL.createObjectURL(file);
    preview.dataset.objectUrl = url;
    image.src = url;
    preview.classList.add("has-image");
  }

  function bindRow(row) {
    var fileInput = row.querySelector('input[type="file"]');
    var titleInput = row.querySelector(".bulk-row__title");
    var removeButton = row.querySelector("[data-remove-row]");

    if (fileInput) {
      fileInput.addEventListener("change", function () {
        var file = fileInput.files && fileInput.files[0];
        if (!file) {
          return;
        }
        showPreview(row, file);
        if (titleInput && !titleInput.value.trim()) {
          titleInput.value = titleFromFilename(file.name);
        }
      });
    }

    if (removeButton) {
      removeButton.addEventListener("click", function () {
        var preview = row.querySelector("[data-row-preview]");
        if (preview && preview.dataset.objectUrl) {
          URL.revokeObjectURL(preview.dataset.objectUrl);
        }
        row.remove();
        renumber();
        if (!getRows().length) {
          addRow();
        }
      });
    }
  }

  function addRow() {
    if (!template || !totalInput) {
      return null;
    }
    var index = parseInt(totalInput.value, 10) || 0;
    var markup = template.innerHTML.replace(/__prefix__/g, String(index));
    var holder = document.createElement("div");
    holder.innerHTML = markup.trim();
    var row = holder.firstElementChild;
    if (!row) {
      return null;
    }
    totalInput.value = String(index + 1);
    rowsContainer.appendChild(row);
    bindRow(row);
    renumber();
    return row;
  }

  function findEmptyRow() {
    return getRows().find(function (row) {
      var fileInput = row.querySelector('input[type="file"]');
      var titleInput = row.querySelector(".bulk-row__title");
      var descriptionInput = row.querySelector(".bulk-row__description");
      return (
        fileInput &&
        fileInput.files.length === 0 &&
        titleInput &&
        !titleInput.value.trim() &&
        descriptionInput &&
        !descriptionInput.value.trim()
      );
    });
  }

  function assignFile(row, file) {
    var fileInput = row.querySelector('input[type="file"]');
    if (!fileInput) {
      return false;
    }
    try {
      var transfer = new DataTransfer();
      transfer.items.add(file);
      fileInput.files = transfer.files;
      fileInput.dispatchEvent(new Event("change", { bubbles: true }));
      return true;
    } catch (error) {
      return false;
    }
  }

  function distributeFiles(fileList) {
    var files = Array.prototype.slice.call(fileList || []).filter(function (file) {
      return file.type.indexOf("image/") === 0;
    });
    if (!files.length) {
      return;
    }

    var failed = 0;
    files.forEach(function (file) {
      var row = findEmptyRow() || addRow();
      if (!row || !assignFile(row, file)) {
        failed += 1;
      }
    });

    if (failed && dropzone) {
      var hint = dropzone.querySelector(".bulk-dropzone__text");
      if (hint) {
        hint.textContent =
          "Your browser could not place all files automatically. Use the image file field on each row instead.";
      }
    }

    var firstMissingDescription = getRows()
      .map(function (row) {
        return row.querySelector(".bulk-row__description");
      })
      .find(function (input) {
        return input && !input.value.trim();
      });
    if (firstMissingDescription) {
      firstMissingDescription.focus({ preventScroll: true });
    }
  }

  if (!canDistribute && picker) {
    picker.disabled = true;
    if (dropzone) {
      dropzone.classList.add("is-disabled");
    }
  }

  if (picker) {
    picker.addEventListener("change", function () {
      distributeFiles(picker.files);
      picker.value = "";
    });
  }

  if (dropzone) {
    ["dragenter", "dragover"].forEach(function (eventName) {
      dropzone.addEventListener(eventName, function (event) {
        event.preventDefault();
        dropzone.classList.add("is-dragover");
      });
    });
    ["dragleave", "dragend", "drop"].forEach(function (eventName) {
      dropzone.addEventListener(eventName, function (event) {
        event.preventDefault();
        dropzone.classList.remove("is-dragover");
      });
    });
    dropzone.addEventListener("drop", function (event) {
      if (event.dataTransfer && event.dataTransfer.files) {
        distributeFiles(event.dataTransfer.files);
      }
    });
  }

  if (addButton) {
    addButton.addEventListener("click", function () {
      var row = addRow();
      if (row) {
        var titleInput = row.querySelector(".bulk-row__title");
        if (titleInput) {
          titleInput.focus();
        }
        row.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }
    });
  }

  getRows().forEach(bindRow);
  renumber();

  form.addEventListener("submit", function () {
    var submitButton = form.querySelector('button[type="submit"]');
    if (submitButton) {
      submitButton.disabled = true;
      submitButton.textContent = "Uploading…";
    }
  });
})();
