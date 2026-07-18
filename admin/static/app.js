const state = {
  password: "",
  menu: {},
  weatherRules: {}
};

const weatherKeyMap = {
  "rainy_stormy": "Rainy",
  "snowy_very_cold": "Snowy",
  "hot_humid": "Sunny",
  "hot_dry": "Sunny",
  "mild_balanced": "Cloudy"
};

const ui = {
  // Auth & Main Dashboard Containers
  authContainer: document.getElementById("auth-container"),
  dashboardContainer: document.getElementById("dashboard-container"),
  passwordInput: document.getElementById("password-input"),
  verifyBtn: document.getElementById("verify-btn"),
  authStatus: document.getElementById("auth-status"),
  logoutBtn: document.getElementById("logout-btn"),
  toast: document.getElementById("toast"),

  // Navigation & Layers
  navItems: document.querySelectorAll(".sidebar-nav .nav-item"),
  layers: document.querySelectorAll(".dashboard-layer"),
  gotoLayer2Btn: document.getElementById("btn-goto-layer2"),
  gotoLayer3Btn: document.getElementById("btn-goto-layer3"),

  // Layer 1 Views
  menuSummaryTableBody: document.getElementById("menu-summary-table-body"),
  recomSummaryContainer: document.getElementById("recom-summary-container"),

  // Layer 2 Views
  menuCardsContainer: document.getElementById("menu-cards-container"),
  addMenuModalBtn: document.getElementById("btn-add-menu-modal"),

  // Layer 3 Views
  recomCardsContainer: document.getElementById("recom-cards-container"),

  // Menu Modal Elements
  menuModal: document.getElementById("menu-modal"),
  menuModalForm: document.getElementById("menu-modal-form"),
  menuModalTitle: document.getElementById("menu-modal-title"),
  menuIdInput: document.getElementById("menu-id-input"),
  menuNameInput: document.getElementById("menu-name-input"),
  menuDescInput: document.getElementById("menu-desc-input"),
  menuTempInput: document.getElementById("menu-temp-input"),
  menuRatingInput: document.getElementById("menu-rating-input"),
  menuCategory1Input: document.getElementById("menu-category1-input"),
  menuCategory2Input: document.getElementById("menu-category2-input"),
  menuCategory3Input: document.getElementById("menu-category3-input"),
  menuImageInput: document.getElementById("menu-image-input"),
  menuImageUpload: document.getElementById("menu-modal-image-upload"),
  deleteMenuModalBtn: document.getElementById("btn-delete-menu-modal"),
  cancelMenuModalBtn: document.getElementById("btn-cancel-menu-modal"),
  closeMenuModalBtn: document.getElementById("btn-close-menu-modal"),

  // Delete Confirm Modal Elements
  deleteConfirmModal: document.getElementById("delete-confirm-modal"),
  deleteMenuName: document.getElementById("delete-menu-name"),
  confirmDeleteBtn: document.getElementById("btn-confirm-delete"),
  cancelDeleteBtn: document.getElementById("btn-cancel-delete"),
  closeDeleteModalBtn: document.getElementById("btn-close-delete-modal"),

  // Recommendation Modal Elements
  recomModal: document.getElementById("recom-modal"),
  recomModalTitle: document.getElementById("recom-modal-title"),
  recomRuleKey: document.getElementById("recom-rule-key"),
  recomModalForm: document.getElementById("recom-modal-form"),
  recomSelect1: document.getElementById("recom-select-1"),
  recomSelect2: document.getElementById("recom-select-2"),
  recomSelect3: document.getElementById("recom-select-3"),
  recomTempMin: document.getElementById("recom-temp-min"),
  recomTempMax: document.getElementById("recom-temp-max"),
  recomHumidMin: document.getElementById("recom-humid-min"),
  recomHumidMax: document.getElementById("recom-humid-max"),
  cancelRecomModalBtn: document.getElementById("btn-cancel-recom-modal"),
  closeRecomModalBtn: document.getElementById("btn-close-recom-modal"),

  // Crop Modal Elements
  cropModal: document.getElementById("crop-modal"),
  cropperImage: document.getElementById("cropper-image"),
  confirmCropBtn: document.getElementById("btn-confirm-crop"),
  cancelCropBtn: document.getElementById("btn-cancel-crop"),
  closeCropModalBtn: document.getElementById("btn-close-crop-modal")
};

let currentDeleteId = null;
let cropper = null;
let selectedFile = null;

// Utility functions
function showToast(message) {
  ui.toast.textContent = message;
  ui.toast.classList.add("show");
  setTimeout(() => ui.toast.classList.remove("show"), 2500);
}

async function api(path, options = {}) {
  const headers = {
    ...(options.headers || {})
  };

  if (state.password) {
    headers.Authorization = `Bearer ${state.password}`;
  }

  if (options.body && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  const response = await fetch(path, {
    method: options.method || "GET",
    headers,
    body:
      options.body instanceof FormData
        ? options.body
        : options.body
          ? JSON.stringify(options.body)
          : undefined
  });

  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.message || "Terjadi kesalahan pada server.");
  }
  return data;
}

function setAuthStatus(message, type) {
  ui.authStatus.textContent = message;
  ui.authStatus.classList.remove("ok", "error");
  if (type) {
    ui.authStatus.classList.add(type);
  }
}

// Layer Switching Logic
function showLayer(layerId) {
  ui.layers.forEach(layer => {
    if (layer.id === layerId) {
      layer.classList.remove("is-hidden");
    } else {
      layer.classList.add("is-hidden");
    }
  });

  ui.navItems.forEach(item => {
    if (item.dataset.target === layerId) {
      item.classList.add("active");
    } else {
      item.classList.remove("active");
    }
  });
}

// Register sidebar clicks
ui.navItems.forEach(item => {
  item.addEventListener("click", (e) => {
    e.preventDefault();
    const target = item.dataset.target;
    if (target) showLayer(target);
  });
});

// Shortcut buttons on Layer 1
if (ui.gotoLayer2Btn) {
  ui.gotoLayer2Btn.addEventListener("click", () => showLayer("layer-2"));
}
if (ui.gotoLayer3Btn) {
  ui.gotoLayer3Btn.addEventListener("click", () => showLayer("layer-3"));
}

// Render Functions

// Layer 1: Dashboard Summary
function renderLayer1() {
  // Sort coffees by rating descending
  const sortedCoffees = Object.entries(state.menu)
    .map(([id, item]) => ({ id, ...item }))
    .sort((a, b) => b.rating - a.rating);

  // Take top 10 for Menu Summary
  const top10 = sortedCoffees.slice(0, 10);
  
  ui.menuSummaryTableBody.innerHTML = top10.map(coffee => {
    // Find rules that recommend this coffee
    const matchingRules = Object.entries(state.weatherRules)
      .filter(([key, rule]) => (rule.recommendations || []).includes(coffee.id))
      .map(([key, rule]) => weatherKeyMap[key] || key);

    const rulesPillsHtml = matchingRules.length > 0
      ? matchingRules.map(r => `<span class="condition-tag">${r}</span>`).join(" ")
      : `<span class="condition-tag" style="border: none; padding: 0; font-weight: 400;">-</span>`;
    const categoryPillsHtml = (coffee.category || "").split(",")
      .map(c => c.trim())
      .filter(Boolean)
      .map(c => `<span class="category-pill">${c}</span>`)
      .join(" ");

    return `
      <tr>
        <td class="font-serif" style="font-weight: 400;">${coffee.name}</td>
        <td class="table-cell-id"><code>${coffee.id}</code></td>
        <td class="table-cell-category">${categoryPillsHtml}</td>
        <td class="table-cell-rules">${rulesPillsHtml}</td>
      </tr>
    `;
  }).join("");

  // Take top 3 weather states for Recommendation Summary
  // Let's get the first 3 weather rules that exist in config
  const rules = Object.entries(state.weatherRules).slice(0, 3);

  ui.recomSummaryContainer.innerHTML = rules.map(([key, rule]) => {
    const niceWeatherName = weatherKeyMap[key] || key;
    
    // Get recommendations detail
    const recomMenus = (rule.recommendations || []).map(menuId => {
      return { id: menuId, ...(state.menu[menuId] || { name: menuId, rating: 0 }) };
    });

    // Sort recommended menus by rating descending
    recomMenus.sort((a, b) => b.rating - a.rating);

    const menuItemsHtml = recomMenus.map(menu => {
      return `
        <div class="recom-summary-item">
          <span class="recom-summary-name">${menu.name}</span>
          <span class="recom-summary-rating">${menu.rating}/5</span>
        </div>
      `;
    }).join("");

    // Calculate temp and humidity ranges
    let tempInfo = "-";
    if (rule.temp_min !== undefined && rule.temp_max !== undefined) {
      tempInfo = `${rule.temp_min} - ${rule.temp_max}°C`;
    } else if (rule.temp_min !== undefined) {
      tempInfo = `>= ${rule.temp_min}°C`;
    } else if (rule.temp_max !== undefined) {
      tempInfo = `<= ${rule.temp_max}°C`;
    }

    let humidInfo = "-";
    if (rule.humidity_min !== undefined && rule.humidity_max !== undefined) {
      humidInfo = `${rule.humidity_min} - ${rule.humidity_max}%`;
    } else if (rule.humidity_min !== undefined) {
      humidInfo = `>= ${rule.humidity_min}%`;
    } else if (rule.humidity_max !== undefined) {
      humidInfo = `<= ${rule.humidity_max}%`;
    }

    return `
      <div class="recom-summary-card">
        <div class="recom-summary-header">${niceWeatherName}</div>
        <div class="recom-summary-weather-info" style="font-size: 0.85rem; color: var(--accent-milo); margin-top: -12px; margin-bottom: 12px; font-family: var(--font-sans);">
          <div>Temp: ${tempInfo}</div>
          <div>Humidity: ${humidInfo}</div>
        </div>
        <div class="recom-summary-menu-list">
          ${menuItemsHtml}
        </div>
      </div>
    `;
  }).join("");
}

// Layer 2: Complete Menu List
function renderLayer2() {
  const items = Object.entries(state.menu);
  
  ui.menuCardsContainer.innerHTML = items.map(([id, item]) => {
    const imagePath = item.image ? `/assets/images/${item.image}` : '/assets/images/coffee_hot.png';
    const categoryPillsHtml = (item.category || "").split(",")
      .map(c => c.trim())
      .filter(Boolean)
      .map(c => `<span class="menu-card-category-pill">${c}</span>`)
      .join(" ");

    return `
      <div class="menu-card" data-id="${id}">
        <h4 class="menu-card-title">${item.name}</h4>
        <div class="menu-card-img-container">
          <img src="${imagePath}" alt="${item.name}" class="menu-card-img" onerror="this.src='/assets/images/coffee_hot.png'">
        </div>
        <div class="menu-card-rating-cate">
          <div class="menu-card-rating-badge">
            <svg viewBox="0 0 24 24" width="14" height="14" fill="#EFEBE0" stroke="#EFEBE0">
              <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
            </svg>
            <span>${item.rating}/5</span>
          </div>
          <div class="menu-card-categories">
            ${categoryPillsHtml}
          </div>
        </div>
        <button class="btn btn-cream btn-card-configure" type="button" data-action="configure-menu" data-id="${id}">Configure</button>
      </div>
    `;
  }).join("");
}

// Layer 3: Recommendation List
function renderLayer3() {
  const rules = Object.entries(state.weatherRules);
  
  ui.recomCardsContainer.innerHTML = rules.map(([key, rule]) => {
    const niceWeatherName = weatherKeyMap[key] || key;
    
    // Get recommendations detail
    const recomMenus = (rule.recommendations || []).map(menuId => {
      return { id: menuId, ...(state.menu[menuId] || { name: menuId, rating: 0 }) };
    });

    // Sort by rating descending
    recomMenus.sort((a, b) => b.rating - a.rating);

    const menusHtml = recomMenus.map(menu => {
      return `
        <div class="recom-card-menu-item">
          <span class="recom-card-menu-name">${menu.name}</span>
          <span class="recom-card-menu-rating">${menu.rating}/5</span>
        </div>
      `;
    }).join("");

    // Calculate temp and humidity ranges
    let tempInfo = "-";
    if (rule.temp_min !== undefined && rule.temp_max !== undefined) {
      tempInfo = `${rule.temp_min} - ${rule.temp_max}°C`;
    } else if (rule.temp_min !== undefined) {
      tempInfo = `>= ${rule.temp_min}°C`;
    } else if (rule.temp_max !== undefined) {
      tempInfo = `<= ${rule.temp_max}°C`;
    }

    let humidInfo = "-";
    if (rule.humidity_min !== undefined && rule.humidity_max !== undefined) {
      humidInfo = `${rule.humidity_min} - ${rule.humidity_max}%`;
    } else if (rule.humidity_min !== undefined) {
      humidInfo = `>= ${rule.humidity_min}%`;
    } else if (rule.humidity_max !== undefined) {
      humidInfo = `<= ${rule.humidity_max}%`;
    }

    return `
      <div class="recom-card" data-key="${key}">
        <div class="recom-card-header">
          <h4 class="recom-card-title">${niceWeatherName}</h4>
          <button class="btn btn-cream btn-recom-configure" type="button" data-action="configure-recom" data-key="${key}">Configure</button>
        </div>
        <div class="recom-card-weather-info" style="font-size: 0.95rem; color: var(--accent-milo); margin-top: -10px; margin-bottom: 15px; display: flex; gap: 20px; font-family: var(--font-sans);">
          <span><strong>Temp:</strong> ${tempInfo}</span>
          <span><strong>Humidity:</strong> ${humidInfo}</span>
        </div>
        <div class="recom-card-menu-list">
          ${menusHtml}
        </div>
      </div>
    `;
  }).join("");
}

async function loadDashboardData() {
  const [menuRes, weatherRes] = await Promise.all([
    api("/api/menu"),
    api("/api/weather-config")
  ]);
  state.menu = menuRes.data || {};
  state.weatherRules = weatherRes.data || {};
  
  renderLayer1();
  renderLayer2();
  renderLayer3();
}

// MODAL CONTROLS

// 1. Menu Modal
function openAddMenuModal() {
  ui.menuModalTitle.textContent = "Tambah Menu Baru";
  ui.menuModalForm.reset();
  ui.menuIdInput.removeAttribute("readonly");
  ui.deleteMenuModalBtn.classList.add("is-hidden");
  ui.menuModal.classList.remove("is-hidden");
}

function openEditMenuModal(id) {
  const item = state.menu[id];
  if (!item) return;

  ui.menuModalTitle.textContent = "Ubah Menu";
  ui.menuIdInput.value = id;
  ui.menuIdInput.setAttribute("readonly", "true");
  ui.menuNameInput.value = item.name || "";
  ui.menuDescInput.value = item.description || "";
  ui.menuTempInput.value = item.temp_type || "hot";
  ui.menuRatingInput.value = item.rating ?? "";
  
  const cats = (item.category || "").split(",").map(c => c.trim()).filter(Boolean);
  ui.menuCategory1Input.value = cats[0] || "";
  ui.menuCategory2Input.value = cats[1] || "";
  ui.menuCategory3Input.value = cats[2] || "";

  ui.menuImageInput.value = item.image || "";
  
  ui.deleteMenuModalBtn.classList.remove("is-hidden");
  ui.menuModal.classList.remove("is-hidden");
}

function closeMenuModal() {
  ui.menuModal.classList.add("is-hidden");
  ui.menuModalForm.reset();
}

// 2. Delete Confirm Modal
function openDeleteConfirmModal(id) {
  const item = state.menu[id];
  if (!item) return;
  currentDeleteId = id;
  ui.deleteMenuName.textContent = item.name;
  ui.deleteConfirmModal.classList.remove("is-hidden");
}

function closeDeleteConfirmModal() {
  ui.deleteConfirmModal.classList.add("is-hidden");
  currentDeleteId = null;
}

// 3. Recommendation Modal
function openRecomModal(ruleKey) {
  const rule = state.weatherRules[ruleKey];
  if (!rule) return;

  const niceName = weatherKeyMap[ruleKey] || ruleKey;
  ui.recomModalTitle.textContent = `Konfigurasi Rekomendasi - ${niceName}`;
  ui.recomRuleKey.value = ruleKey;

  // Populate Select Dropdowns with all available menu items
  const optionsHtml = Object.entries(state.menu).map(([id, item]) => {
    return `<option value="${id}">${item.name} (${item.rating}/5)</option>`;
  }).join("");

  ui.recomSelect1.innerHTML = optionsHtml;
  ui.recomSelect2.innerHTML = optionsHtml;
  ui.recomSelect3.innerHTML = optionsHtml;

  // Pre-fill selections
  const currentRecoms = rule.recommendations || [];
  if (currentRecoms[0]) ui.recomSelect1.value = currentRecoms[0];
  if (currentRecoms[1]) ui.recomSelect2.value = currentRecoms[1];
  if (currentRecoms[2]) ui.recomSelect3.value = currentRecoms[2];

  // Pre-fill weather bounds configuration
  ui.recomTempMin.value = rule.temp_min !== undefined ? rule.temp_min : "";
  ui.recomTempMax.value = rule.temp_max !== undefined ? rule.temp_max : "";
  ui.recomHumidMin.value = rule.humidity_min !== undefined ? rule.humidity_min : "";
  ui.recomHumidMax.value = rule.humidity_max !== undefined ? rule.humidity_max : "";

  ui.recomModal.classList.remove("is-hidden");
}

function closeRecomModal() {
  ui.recomModal.classList.add("is-hidden");
}

// BUTTON / EVENT LISTENERS

// Sidebar Add Menu Button (Layer 2)
if (ui.addMenuModalBtn) {
  ui.addMenuModalBtn.addEventListener("click", openAddMenuModal);
}

// Card Actions delegation (Layer 2 Edit / Layer 3 Configure)
document.addEventListener("click", (e) => {
  const target = e.target;
  if (!target || !(target instanceof HTMLElement)) return;

  const action = target.dataset.action;
  const id = target.dataset.id;
  const key = target.dataset.key;

  if (action === "configure-menu" && id) {
    openEditMenuModal(id);
  } else if (action === "configure-recom" && key) {
    openRecomModal(key);
  }
});

// Close buttons for modals
if (ui.closeMenuModalBtn) ui.closeMenuModalBtn.addEventListener("click", closeMenuModal);
if (ui.cancelMenuModalBtn) ui.cancelMenuModalBtn.addEventListener("click", closeMenuModal);
if (ui.closeDeleteModalBtn) ui.closeDeleteModalBtn.addEventListener("click", closeDeleteConfirmModal);
if (ui.cancelDeleteBtn) ui.cancelDeleteBtn.addEventListener("click", closeDeleteConfirmModal);
if (ui.closeRecomModalBtn) ui.closeRecomModalBtn.addEventListener("click", closeRecomModal);
if (ui.cancelRecomModalBtn) ui.cancelRecomModalBtn.addEventListener("click", closeRecomModal);

// Crop modal helper functions
function openCropModal(file) {
  selectedFile = file;
  const reader = new FileReader();
  reader.onload = (e) => {
    ui.cropperImage.src = e.target.result;
    ui.cropModal.classList.remove("is-hidden");
    
    // Destroy previous cropper if any
    if (cropper) {
      cropper.destroy();
    }
    
    // Initialize cropper with aspect ratio 433.33 / 400
    cropper = new Cropper(ui.cropperImage, {
      aspectRatio: 433.33 / 400.0,
      viewMode: 1,
      dragMode: 'move',
      autoCropArea: 1,
      restore: false,
      guides: true,
      center: true,
      highlight: false,
      cropBoxMovable: true,
      cropBoxResizable: true,
      toggleDragModeOnDblclick: false
    });
  };
  reader.readAsDataURL(file);
}

function closeCropModal() {
  ui.cropModal.classList.add("is-hidden");
  if (cropper) {
    cropper.destroy();
    cropper = null;
  }
  selectedFile = null;
  if (ui.menuImageUpload) {
    ui.menuImageUpload.value = "";
  }
}

// Register close crop modal listeners
if (ui.closeCropModalBtn) ui.closeCropModalBtn.addEventListener("click", closeCropModal);
if (ui.cancelCropBtn) ui.cancelCropBtn.addEventListener("click", closeCropModal);

// Crop & Upload action
if (ui.confirmCropBtn) {
  ui.confirmCropBtn.addEventListener("click", () => {
    if (!cropper || !selectedFile) return;
    
    ui.confirmCropBtn.disabled = true;
    ui.confirmCropBtn.textContent = "Uploading...";
    
    // Get cropped canvas
    cropper.getCroppedCanvas({
      width: 433,
      height: 400
    }).toBlob(async (blob) => {
      if (!blob) {
        showToast("Gagal memotong gambar.");
        ui.confirmCropBtn.disabled = false;
        ui.confirmCropBtn.textContent = "Crop & Upload";
        return;
      }
      
      const formData = new FormData();
      // Preserve file name and extension
      formData.append("file", blob, selectedFile.name);
      
      try {
        const result = await api("/api/upload/image", { method: "POST", body: formData });
        ui.menuImageInput.value = result.data.filename;
        showToast("Upload gambar berhasil.");
        closeCropModal();
      } catch (error) {
        showToast(error.message);
      } finally {
        ui.confirmCropBtn.disabled = false;
        ui.confirmCropBtn.textContent = "Crop & Upload";
      }
    }, selectedFile.type || 'image/png');
  });
}

// Upload image within modal triggering Cropper
if (ui.menuImageUpload) {
  ui.menuImageUpload.addEventListener("change", (event) => {
    const file = event.target.files?.[0];
    if (!file) return;
    openCropModal(file);
  });
}

// Delete menu action inside Menu modal
if (ui.deleteMenuModalBtn) {
  ui.deleteMenuModalBtn.addEventListener("click", () => {
    const id = ui.menuIdInput.value;
    if (id) {
      openDeleteConfirmModal(id);
    }
  });
}

// Confirm Delete action
if (ui.confirmDeleteBtn) {
  ui.confirmDeleteBtn.addEventListener("click", async () => {
    if (!currentDeleteId) return;

    try {
      await api(`/api/menu/${currentDeleteId}`, { method: "DELETE" });
      showToast("Menu berhasil dihapus.");
      closeDeleteConfirmModal();
      closeMenuModal();
      await loadDashboardData();
    } catch (error) {
      showToast(error.message);
    }
  });
}

// Save/Submit Menu Form
if (ui.menuModalForm) {
  ui.menuModalForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const formData = new FormData(ui.menuModalForm);
    const cat1 = String(formData.get("category1") || "").trim();
    const cat2 = String(formData.get("category2") || "").trim();
    const cat3 = String(formData.get("category3") || "").trim();
    const categoriesList = [cat1, cat2, cat3].filter(Boolean);
    const categoryString = categoriesList.join(", ");

    const payload = {
      id: String(formData.get("id")).trim(),
      name: String(formData.get("name")).trim(),
      description: String(formData.get("description")).trim(),
      temp_type: String(formData.get("temp_type")).trim(),
      image: String(formData.get("image")).trim(),
      rating: Number(formData.get("rating")),
      category: categoryString
    };

    if (!payload.id || !payload.name) {
      showToast("ID dan Nama Menu wajib diisi.");
      return;
    }

    try {
      if (state.menu[payload.id] && ui.menuIdInput.hasAttribute("readonly")) {
        // Edit mode
        const updatePayload = { ...payload };
        delete updatePayload.id;
        await api(`/api/menu/${payload.id}`, { method: "PUT", body: updatePayload });
        showToast("Menu berhasil diperbarui.");
      } else {
        // Add mode
        if (state.menu[payload.id]) {
          showToast("ID Menu sudah terpakai.");
          return;
        }
        await api("/api/menu", { method: "POST", body: payload });
        showToast("Menu berhasil ditambahkan.");
      }
      closeMenuModal();
      await loadDashboardData();
    } catch (error) {
      showToast(error.message);
    }
  });
}

// Save/Submit Recommendation Form
if (ui.recomModalForm) {
  ui.recomModalForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const ruleKey = ui.recomRuleKey.value;
    const menu1 = ui.recomSelect1.value;
    const menu2 = ui.recomSelect2.value;
    const menu3 = ui.recomSelect3.value;

    if (!menu1 || !menu2 || !menu3) {
      showToast("Harap pilih 3 menu rekomendasi.");
      return;
    }

    // Check for uniqueness
    if (menu1 === menu2 || menu1 === menu3 || menu2 === menu3) {
      showToast("Harap pilih 3 menu yang berbeda.");
      return;
    }

    // Sort recommendations by rating descending
    const selectedMenus = [menu1, menu2, menu3];
    selectedMenus.sort((a, b) => {
      const ratingA = state.menu[a]?.rating || 0;
      const ratingB = state.menu[b]?.rating || 0;
      return ratingB - ratingA;
    });

    // We must preserve other fields of the weather rules like conditions, temp_min etc.
    const existingRule = state.weatherRules[ruleKey] || {};
    const tempMinVal = ui.recomTempMin.value.trim();
    const tempMaxVal = ui.recomTempMax.value.trim();
    const humidMinVal = ui.recomHumidMin.value.trim();
    const humidMaxVal = ui.recomHumidMax.value.trim();

    const payload = {
      ...existingRule,
      recommendations: selectedMenus
    };

    if (tempMinVal !== "") payload.temp_min = Number(tempMinVal);
    else delete payload.temp_min;

    if (tempMaxVal !== "") payload.temp_max = Number(tempMaxVal);
    else delete payload.temp_max;

    if (humidMinVal !== "") payload.humidity_min = Number(humidMinVal);
    else delete payload.humidity_min;

    if (humidMaxVal !== "") payload.humidity_max = Number(humidMaxVal);
    else delete payload.humidity_max;

    try {
      await api(`/api/weather-config/${ruleKey}`, { method: "PUT", body: payload });
      showToast("Rekomendasi cuaca berhasil disimpan.");
      closeRecomModal();
      await loadDashboardData();
    } catch (error) {
      showToast(error.message);
    }
  });
}

// Verification action (Login)
ui.verifyBtn.addEventListener("click", async () => {
  const password = ui.passwordInput.value.trim();
  if (!password) {
    setAuthStatus("Password wajib diisi.", "error");
    return;
  }

  try {
    await fetch("/api/auth/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ password })
    }).then(async (res) => {
      const data = await res.json();
      if (!res.ok || !data.success) {
        throw new Error(data.message || "Password tidak valid.");
      }
    });

    state.password = password;
    
    // Toggle screens
    ui.authContainer.classList.add("is-hidden");
    ui.dashboardContainer.classList.remove("is-hidden");
    
    setAuthStatus("Akses terverifikasi.", "ok");
    
    showLayer("layer-1"); // Default to Layer 1 after login
    await loadDashboardData();
    showToast("Berhasil login ke dashboard.");
  } catch (error) {
    setAuthStatus(error.message, "error");
  }
});

// Submit with Enter key
ui.passwordInput.addEventListener("keydown", (event) => {
  if (event.key === "Enter") {
    ui.verifyBtn.click();
  }
});

// Logout action
if (ui.logoutBtn) {
  ui.logoutBtn.addEventListener("click", () => {
    state.password = "";
    ui.passwordInput.value = "";
    ui.authContainer.classList.remove("is-hidden");
    ui.dashboardContainer.classList.add("is-hidden");
    setAuthStatus("Belum terverifikasi.", "");
    showLayer("layer-1");
    showToast("Berhasil logout.");
  });
}

// Dynamic greeting check matching Windows application logic
function updateGreeting() {
  const now = new Date();
  const hour = now.getHours();
  let greetingWord = "Morning";
  
  if (hour < 12) {
    greetingWord = "Morning";
  } else if (hour >= 12 && hour < 18) {
    greetingWord = "Afternoon";
  } else {
    greetingWord = "Evening";
  }

  // Update auth greeting on the left (with newline as in Figma)
  const authGreeting = document.getElementById("auth-greeting");
  if (authGreeting) {
    authGreeting.innerHTML = `${greetingWord},<br>Admin`;
  }

  // Update dashboard greeting (single line)
  const dashGreeting = document.getElementById("dashboard-greeting");
  if (dashGreeting) {
    dashGreeting.textContent = `${greetingWord}, Admin`;
  }
}

// Initial update and set interval to run every second
updateGreeting();
setInterval(updateGreeting, 1000);
