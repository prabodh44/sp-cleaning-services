/**
 * Quote form progressive enhancement (US-6.1 acceptance criteria):
 * "Service Type dropdown dynamically shows relevant sub-services once
 * selected."
 *
 * Without this script the form still works fully: the "Specific Service"
 * dropdown (rendered server-side in apps/quotes/forms.py) lists every
 * sub-service labelled "Category — Name", so a visitor can still find and
 * pick the right one manually. With this script, choosing a Service Type
 * narrows that dropdown down to just the relevant options, which is faster
 * and less confusing.
 *
 * Data source: a small JSON blob the view serialises into the page
 * (#subservices-data), shaped like:
 *   { "<category_id>": [ { "id": 1, "name": "...", "is_addon": false }, ... ] }
 */
document.addEventListener("DOMContentLoaded", function () {
  var dataEl = document.getElementById("subservices-data");
  var categorySelect = document.getElementById("id_service_category");
  var subServiceSelect = document.getElementById("id_sub_service");

  if (!dataEl || !categorySelect || !subServiceSelect) {
    return; // Quote form isn't on this page, or markup changed unexpectedly.
  }

  var subservicesByCategory;
  try {
    subservicesByCategory = JSON.parse(dataEl.textContent);
  } catch (err) {
    return; // Malformed data: leave the full, unfiltered dropdown in place.
  }

  // Remember which sub-service was already selected (e.g. after a
  // validation error round-trip) so we can re-select it once the dropdown
  // is rebuilt for its category.
  var initiallySelectedId = subServiceSelect.getAttribute("data-initial") || "";

  function populateSubServices(categoryId, selectedId) {
    var options = subservicesByCategory[categoryId] || [];

    subServiceSelect.innerHTML = "";

    var placeholder = document.createElement("option");
    placeholder.value = "";
    placeholder.textContent = options.length
      ? "Select a specific service (optional)"
      : "No specific sub-services for this category";
    subServiceSelect.appendChild(placeholder);

    options.forEach(function (item) {
      var opt = document.createElement("option");
      opt.value = item.id;
      opt.textContent = item.name + (item.is_addon ? " (Add-on service)" : "");
      if (String(item.id) === String(selectedId)) {
        opt.selected = true;
      }
      subServiceSelect.appendChild(opt);
    });
  }

  categorySelect.addEventListener("change", function () {
    populateSubServices(this.value, null);
  });

  // On page load, if a category is already selected (either because the
  // visitor arrived via a "Request a Quote" link for a specific service, or
  // because the form is re-rendering after a validation error), filter the
  // dropdown immediately instead of waiting for a change event.
  if (categorySelect.value) {
    populateSubServices(categorySelect.value, initiallySelectedId);
  }
});
