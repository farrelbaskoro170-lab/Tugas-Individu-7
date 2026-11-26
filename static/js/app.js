document.addEventListener("DOMContentLoaded", () => {
  // 1. Announcement Marquee Pause/Play Toggle (R-39)
  const marqueeBar = document.getElementById("marqueeBar");
  const marqueeToggle = document.getElementById("marqueeToggle");
  if (marqueeBar && marqueeToggle) {
    marqueeToggle.addEventListener("click", () => {
      const isPaused = marqueeBar.classList.toggle("is-paused");
      marqueeToggle.setAttribute("aria-pressed", String(isPaused));
      marqueeToggle.textContent = isPaused ? "PLAY" : "PAUSE";
    });
  }

  // 2. Dark Mega-Dropdown Toggle + Escape Key Close
  const megaBtn = document.getElementById("megaMenuBtn");
  const megaPanel = document.getElementById("megaMenuPanel");
  const megaClose = document.getElementById("megaMenuClose");

  const setMegaState = (open) => {
    if (!megaBtn || !megaPanel) return;
    megaPanel.classList.toggle("is-open", open);
    megaBtn.setAttribute("aria-expanded", String(open));
  };

  if (megaBtn && megaPanel) {
    megaBtn.addEventListener("click", () => {
      setMegaState(!megaPanel.classList.contains("is-open"));
    });
  }
  if (megaClose) {
    megaClose.addEventListener("click", () => {
      setMegaState(false);
      if (megaBtn) megaBtn.focus();
    });
  }
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && megaPanel && megaPanel.classList.contains("is-open")) {
      setMegaState(false);
      if (megaBtn) megaBtn.focus();
    }
  });

  // 3. Navbar Search Trigger (focuses search on Catalog or navigates to Catalog)
  const navSearchBtn = document.getElementById("navSearchBtn");
  const catalogSearchInput = document.getElementById("catalogSearchInput");
  if (navSearchBtn) {
    navSearchBtn.addEventListener("click", () => {
      if (catalogSearchInput) {
        catalogSearchInput.scrollIntoView({ behavior: "smooth", block: "center" });
        catalogSearchInput.focus();
      } else {
        window.location.href = "/#catalog";
      }
    });
  }

  // 4. Hero Carousel Controls
  const slidesNode = document.getElementById("heroSlidesData");
  if (slidesNode) {
    const slides = JSON.parse(slidesNode.textContent);
    let slideIndex = 0;

    const heroImg = document.getElementById("heroSlideImg");
    const heroBrand = document.getElementById("heroSlideBrand");
    const heroTitle = document.getElementById("heroSlideTitle");
    const heroSpec = document.getElementById("heroSlideSpec");
    const heroPrice = document.getElementById("heroSlidePrice");
    const heroCta = document.getElementById("heroSlideCta");
    const heroPrev = document.getElementById("heroPrev");
    const heroNext = document.getElementById("heroNext");

    const renderSlide = (idx) => {
      const item = slides[idx];
      if (!item) return;
      heroImg.src = item.image;
      heroImg.alt = item.nama;
      heroBrand.textContent = item.brand;
      heroTitle.textContent = item.nama;
      heroSpec.textContent = item.spesifikasi;
      heroPrice.textContent = item.harga;
      heroCta.href = item.preorderUrl;
    };

    if (heroPrev) {
      heroPrev.addEventListener("click", () => {
        slideIndex = (slideIndex - 1 + slides.length) % slides.length;
        renderSlide(slideIndex);
      });
    }
    if (heroNext) {
      heroNext.addEventListener("click", () => {
        slideIndex = (slideIndex + 1) % slides.length;
        renderSlide(slideIndex);
      });
    }
  }

  // 5. Category Cards & Live Search Filtering
  const filterButtons = document.querySelectorAll("[data-category-filter]");
  const catalogItems = document.querySelectorAll(".catalog-item");
  const resultCount = document.getElementById("catalogResultCount");
  const emptyState = document.getElementById("catalogEmptyState");
  const resetBtn = document.getElementById("resetCatalogFilter");

  let activeCategory = "ALL";
  const initialSelected = document.querySelector(".bsg-cat-card.is-selected");
  if (initialSelected) {
    activeCategory = initialSelected.dataset.categoryFilter || "ALL";
  }

  const applyCatalogFilter = () => {
    if (!catalogItems.length) return;
    const query = (catalogSearchInput ? catalogSearchInput.value : "").trim().toLowerCase();
    let visibleCount = 0;

    catalogItems.forEach((item) => {
      const brand = item.dataset.brand || "";
      const haystack = item.dataset.search || "";
      const matchesCat = activeCategory === "ALL" || brand === activeCategory;
      const matchesQuery = !query || haystack.includes(query);
      const show = matchesCat && matchesQuery;
      item.classList.toggle("d-none", !show);
      if (show) visibleCount += 1;
    });

    if (resultCount) {
      const label = activeCategory === "ALL" ? "semua kategori" : activeCategory;
      resultCount.textContent = `Menampilkan ${visibleCount} unit (${label}).`;
    }
    if (emptyState) {
      emptyState.classList.toggle("d-none", visibleCount > 0);
    }

    filterButtons.forEach((btn) => {
      const target = btn.dataset.categoryFilter;
      const selected = target === activeCategory;
      if (btn.classList.contains("bsg-cat-card")) {
        btn.classList.toggle("is-selected", selected);
        btn.setAttribute("aria-pressed", String(selected));
      } else {
        btn.classList.toggle("is-active", selected);
      }
    });
  };

  filterButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.categoryFilter || "ALL";
      activeCategory = activeCategory === target && target !== "ALL" ? "ALL" : target;
      applyCatalogFilter();
    });
  });

  if (catalogSearchInput) {
    catalogSearchInput.addEventListener("input", applyCatalogFilter);
  }
  if (resetBtn) {
    resetBtn.addEventListener("click", () => {
      activeCategory = "ALL";
      if (catalogSearchInput) catalogSearchInput.value = "";
      applyCatalogFilter();
    });
  }
  if (catalogItems.length) {
    applyCatalogFilter();
  }

  // 6. Quick View Modal Population
  const qvButtons = document.querySelectorAll(".quick-view-btn");
  if (qvButtons.length) {
    const qvImage = document.getElementById("qvImage");
    const qvBrand = document.getElementById("qvBrand");
    const qvStock = document.getElementById("qvStock");
    const qvName = document.getElementById("qvName");
    const qvPrice = document.getElementById("qvPrice");
    const qvSpec = document.getElementById("qvSpec");
    const qvPreorderBtn = document.getElementById("qvPreorderBtn");

    qvButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const stok = Number(btn.dataset.stok || "0");
        qvImage.src = btn.dataset.image;
        qvImage.alt = btn.dataset.nama;
        qvBrand.textContent = btn.dataset.brand;
        qvName.textContent = btn.dataset.nama;
        qvPrice.textContent = btn.dataset.harga;
        qvSpec.textContent = btn.dataset.spec;
        qvPreorderBtn.href = btn.dataset.preorderUrl;

        qvStock.textContent = stok > 0 ? `Stok Tersedia: ${stok} unit` : "Stok Habis";
        qvStock.className = `small fw-semibold ${stok > 0 ? "text-success" : "text-danger"}`;
      });
    });
  }

  // 7. Store Locator Pill Interaction
  const storePills = document.querySelectorAll(".bsg-store-pill");
  const storeDetailBox = document.getElementById("storeDetailBox");
  if (storePills.length && storeDetailBox) {
    const sCity = document.getElementById("storeDetailCity");
    const sName = document.getElementById("storeDetailName");
    const sAddress = document.getElementById("storeDetailAddress");
    const sHours = document.getElementById("storeDetailHours");
    const sCta = document.getElementById("storeDetailCta");

    storePills.forEach((pill) => {
      pill.addEventListener("click", () => {
        storePills.forEach((p) => p.classList.remove("is-selected"));
        pill.classList.add("is-selected");
        sCity.textContent = pill.dataset.storeCity;
        sName.textContent = pill.dataset.storeName;
        sAddress.textContent = pill.dataset.storeAddress;
        sHours.textContent = pill.dataset.storeHours;
        sCta.href = pill.dataset.storeUrl;
        storeDetailBox.classList.remove("d-none");
      });
    });
  }
});
