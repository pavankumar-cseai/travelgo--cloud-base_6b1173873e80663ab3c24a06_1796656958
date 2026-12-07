document.addEventListener("DOMContentLoaded", () => {
  // Monochrome Theme Toggle (Light <-> Dark)
  const themeToggle = document.getElementById("theme-toggle");
  const syncThemeLabel = () => {
    if (!themeToggle) return;
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    themeToggle.textContent = isDark ? "Light Mode" : "Dark Mode";
    themeToggle.setAttribute("aria-pressed", String(isDark));
  };
  syncThemeLabel();

  if (themeToggle) {
    themeToggle.addEventListener("click", () => {
      const isDark = document.documentElement.getAttribute("data-theme") === "dark";
      const nextTheme = isDark ? "light" : "dark";
      if (nextTheme === "dark") {
        document.documentElement.setAttribute("data-theme", "dark");
      } else {
        document.documentElement.removeAttribute("data-theme");
      }
      localStorage.setItem("travelgo-theme", nextTheme);
      syncThemeLabel();
    });
  }

  // Home page search tab switcher
  const tabButtons = document.querySelectorAll("[data-tab-target]");
  const searchPanels = document.querySelectorAll("[data-tab-panel]");

  tabButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.getAttribute("data-tab-target");
      tabButtons.forEach((b) => b.classList.remove("active"));
      searchPanels.forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      const panel = document.querySelector(`[data-tab-panel="${target}"]`);
      if (panel) panel.classList.add("active");
    });
  });

  // Dynamic Bus Seat Selection
  const seatMapContainer = document.getElementById("bus-seat-map");
  if (seatMapContainer) {
    const unitPrice = parseFloat(seatMapContainer.dataset.unitPrice || "0");
    const selectedInput = document.getElementById("selected-seats-input");
    const selectedDisplay = document.getElementById("selected-seats-display");
    const subtotalDisplay = document.getElementById("fare-subtotal");
    const taxesDisplay = document.getElementById("fare-taxes");
    const totalDisplay = document.getElementById("fare-total");
    const submitBtn = document.getElementById("confirm-seat-btn");

    const selectedSeats = new Set();

    const updateSummary = () => {
      const sorted = Array.from(selectedSeats).sort();
      selectedInput.value = sorted.join(",");
      selectedDisplay.textContent = sorted.length ? sorted.join(", ") : "None selected";

      const subtotal = unitPrice * sorted.length;
      const taxes = subtotal * 0.08;
      const total = subtotal + taxes;

      subtotalDisplay.textContent = `₹${subtotal.toFixed(2)}`;
      taxesDisplay.textContent = `₹${taxes.toFixed(2)}`;
      totalDisplay.textContent = `₹${total.toFixed(2)}`;
      submitBtn.disabled = sorted.length === 0;
    };

    seatMapContainer.querySelectorAll(".seat-btn:not(:disabled)").forEach((btn) => {
      btn.addEventListener("click", () => {
        const seat = btn.dataset.seat;
        if (selectedSeats.has(seat)) {
          selectedSeats.delete(seat);
          btn.classList.remove("selected");
        } else {
          if (selectedSeats.size >= 6) {
            alert("You can select up to 6 seats per booking.");
            return;
          }
          selectedSeats.add(seat);
          btn.classList.add("selected");
        }
        updateSummary();
      });
    });

    updateSummary();
  }

  // Dynamic price preview for Train / Flight / Hotel booking page
  const itemBookingForm = document.getElementById("item-booking-form");
  if (itemBookingForm) {
    const optionSelect = document.getElementById("selected_option");
    const quantityInput = document.getElementById("quantity");
    const nightsInput = document.getElementById("nights");
    const subtotalEl = document.getElementById("item-subtotal");
    const taxesEl = document.getElementById("item-taxes");
    const totalEl = document.getElementById("item-total");

    const recalcItemTotal = () => {
      const selectedOpt = optionSelect.options[optionSelect.selectedIndex];
      const unitPrice = parseFloat(selectedOpt.dataset.price || "0");
      const qty = Math.max(1, parseInt(quantityInput?.value || "1", 10));
      const nights = nightsInput ? Math.max(1, parseInt(nightsInput.value || "1", 10)) : 1;

      const subtotal = unitPrice * qty * nights;
      const taxes = subtotal * 0.1;
      const total = subtotal + taxes;

      subtotalEl.textContent = `₹${subtotal.toFixed(2)}`;
      taxesEl.textContent = `₹${taxes.toFixed(2)}`;
      totalEl.textContent = `₹${total.toFixed(2)}`;
    };

    optionSelect?.addEventListener("change", recalcItemTotal);
    quantityInput?.addEventListener("input", recalcItemTotal);
    nightsInput?.addEventListener("input", recalcItemTotal);
    recalcItemTotal();
  }
});
