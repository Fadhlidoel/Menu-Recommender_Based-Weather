const state = {
  password: "",
  menu: {},
  weatherRules: {}
};

const ui = {
  authContainer: document.getElementById("auth-container"),
  dashboardContainer: document.getElementById("dashboard-container"),
  dashboardContent: document.getElementById("dashboard-content"),
  passwordInput: document.getElementById("password-input"),
  verifyBtn: document.getElementById("verify-btn"),
  authStatus: document.getElementById("auth-status"),
  logoutBtn: document.getElementById("logout-btn"),
  menuForm: document.getElementById("menu-form"),
  menuTableBody: document.getElementById("menu-table-body"),
  menuResetBtn: document.getElementById("menu-reset-btn"),
  weatherForm: document.getElementById("weather-form"),
  weatherTableBody: document.getElementById("weather-table-body"),
  weatherResetBtn: document.getElementById("weather-reset-btn"),
  imageUploadInput: document.getElementById("image-upload-input"),
  toast: document.getElementById("toast")
};

function showToast(message) {
  ui.toast.textContent = message;
  ui.toast.classList.add("show");
  setTimeout(() => ui.toast.classList.remove("show"), 2500);
}

function parseCsv(value) {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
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

function renderMenuTable() {
  const rows = Object.entries(state.menu);
  ui.menuTableBody.innerHTML = rows
    .map(([id, item]) => {
      return `
        <tr>
          <td><code>${id}</code></td>
          <td class="font-serif">${item.name}</td>
          <td>
            <div class="rating-badge">
              <svg viewBox="0 0 24 24" width="14" height="14" fill="#AD8B80" stroke="#AD8B80">
                <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
              </svg>
              <span>${item.rating}</span>
            </div>
          </td>
          <td><span class="category-pill">${item.category}</span></td>
          <td class="button-row">
            <button class="btn btn-edit" type="button" data-action="edit-menu" data-id="${id}">Edit</button>
            <button class="btn btn-danger" type="button" data-action="delete-menu" data-id="${id}">Hapus</button>
          </td>
        </tr>
      `;
    })
    .join("");
}

function renderWeatherTable() {
  const rows = Object.entries(state.weatherRules);
  ui.weatherTableBody.innerHTML = rows
    .map(([key, rule]) => {
      const conditions = (rule.conditions || []).map(c => `<span class="condition-tag">${c}</span>`).join(" ");
      const recommendations = (rule.recommendations || []).map(r => `<code>${r}</code>`).join(", ");
      return `
        <tr>
          <td><code>${key}</code></td>
          <td>${conditions}</td>
          <td>${recommendations}</td>
          <td class="button-row">
            <button class="btn btn-edit" type="button" data-action="edit-rule" data-key="${key}">Edit</button>
            <button class="btn btn-danger" type="button" data-action="delete-rule" data-key="${key}">Hapus</button>
          </td>
        </tr>
      `;
    })
    .join("");
}

async function loadDashboardData() {
  const [menuRes, weatherRes] = await Promise.all([
    api("/api/menu"),
    api("/api/weather-config")
  ]);
  state.menu = menuRes.data || {};
  state.weatherRules = weatherRes.data || {};
  renderMenuTable();
  renderWeatherTable();
}

function resetMenuForm() {
  ui.menuForm.reset();
  const idInput = ui.menuForm.elements.id;
  if (idInput) idInput.removeAttribute("readonly");
}

function resetWeatherForm() {
  ui.weatherForm.reset();
  const ruleKeyInput = ui.weatherForm.elements.rule_key;
  if (ruleKeyInput) ruleKeyInput.removeAttribute("readonly");
}

// Verification action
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
    showToast("Berhasil logout.");
  });
}

ui.imageUploadInput.addEventListener("change", async (event) => {
  const file = event.target.files?.[0];
  if (!file) {
    return;
  }
  const formData = new FormData();
  formData.append("file", file);

  try {
    const result = await api("/api/upload/image", { method: "POST", body: formData });
    ui.menuForm.elements.image.value = result.data.filename;
    showToast("Upload gambar berhasil.");
  } catch (error) {
    showToast(error.message);
  }
});

ui.menuForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(ui.menuForm);
  const payload = {
    id: String(formData.get("id")).trim(),
    name: String(formData.get("name")).trim(),
    description: String(formData.get("description")).trim(),
    temp_type: String(formData.get("temp_type")).trim(),
    image: String(formData.get("image")).trim(),
    rating: Number(formData.get("rating")),
    category: String(formData.get("category")).trim()
  };

  if (!payload.image) {
    showToast("Isi nama file gambar atau upload gambar terlebih dahulu.");
    return;
  }

  try {
    if (state.menu[payload.id]) {
      const updatePayload = { ...payload };
      delete updatePayload.id;
      await api(`/api/menu/${payload.id}`, { method: "PUT", body: updatePayload });
      showToast("Menu berhasil diperbarui.");
    } else {
      await api("/api/menu", { method: "POST", body: payload });
      showToast("Menu berhasil ditambahkan.");
    }
    await loadDashboardData();
    resetMenuForm();
  } catch (error) {
    showToast(error.message);
  }
});

ui.weatherForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const formData = new FormData(ui.weatherForm);
  const ruleKey = String(formData.get("rule_key")).trim();
  const payload = {
    conditions: parseCsv(String(formData.get("conditions") || "")),
    recommendations: parseCsv(String(formData.get("recommendations") || ""))
  };

  const tempMin = String(formData.get("temp_min")).trim();
  const tempMax = String(formData.get("temp_max")).trim();
  const humidityMin = String(formData.get("humidity_min")).trim();
  const humidityMax = String(formData.get("humidity_max")).trim();

  if (tempMin) payload.temp_min = Number(tempMin);
  if (tempMax) payload.temp_max = Number(tempMax);
  if (humidityMin) payload.humidity_min = Number(humidityMin);
  if (humidityMax) payload.humidity_max = Number(humidityMax);

  try {
    await api(`/api/weather-config/${ruleKey}`, { method: "PUT", body: payload });
    showToast("Rule cuaca berhasil disimpan.");
    await loadDashboardData();
    resetWeatherForm();
  } catch (error) {
    showToast(error.message);
  }
});

ui.menuTableBody.addEventListener("click", async (event) => {
  const target = event.target;
  if (!(target instanceof HTMLElement)) {
    return;
  }

  const action = target.dataset.action;
  const id = target.dataset.id;
  if (!action || !id) {
    return;
  }

  if (action === "edit-menu") {
    const item = state.menu[id];
    if (!item) return;
    ui.menuForm.elements.id.value = id;
    ui.menuForm.elements.id.setAttribute("readonly", "true");
    ui.menuForm.elements.name.value = item.name || "";
    ui.menuForm.elements.description.value = item.description || "";
    ui.menuForm.elements.temp_type.value = item.temp_type || "hot";
    ui.menuForm.elements.image.value = item.image || "";
    ui.menuForm.elements.rating.value = item.rating ?? "";
    ui.menuForm.elements.category.value = item.category || "";
    
    // Scroll smoothly to form
    ui.menuForm.scrollIntoView({ behavior: 'smooth' });
    return;
  }

  if (action === "delete-menu") {
    if (!confirm("Apakah Anda yakin ingin menghapus menu ini?")) return;
    try {
      await api(`/api/menu/${id}`, { method: "DELETE" });
      showToast("Menu berhasil dihapus.");
      await loadDashboardData();
    } catch (error) {
      showToast(error.message);
    }
  }
});

ui.weatherTableBody.addEventListener("click", async (event) => {
  const target = event.target;
  if (!(target instanceof HTMLElement)) {
    return;
  }

  const action = target.dataset.action;
  const key = target.dataset.key;
  if (!action || !key) {
    return;
  }

  if (action === "edit-rule") {
    const rule = state.weatherRules[key];
    if (!rule) return;
    ui.weatherForm.elements.rule_key.value = key;
    ui.weatherForm.elements.rule_key.setAttribute("readonly", "true");
    ui.weatherForm.elements.conditions.value = (rule.conditions || []).join(",");
    ui.weatherForm.elements.recommendations.value = (rule.recommendations || []).join(",");
    ui.weatherForm.elements.temp_min.value = rule.temp_min ?? "";
    ui.weatherForm.elements.temp_max.value = rule.temp_max ?? "";
    ui.weatherForm.elements.humidity_min.value = rule.humidity_min ?? "";
    ui.weatherForm.elements.humidity_max.value = rule.humidity_max ?? "";
    
    // Scroll smoothly to form
    ui.weatherForm.scrollIntoView({ behavior: 'smooth' });
    return;
  }

  if (action === "delete-rule") {
    if (!confirm("Apakah Anda yakin ingin menghapus rule cuaca ini?")) return;
    try {
      await api(`/api/weather-config/${key}`, { method: "DELETE" });
      showToast("Rule cuaca berhasil dihapus.");
      await loadDashboardData();
    } catch (error) {
      showToast(error.message);
    }
  }
});

ui.menuResetBtn.addEventListener("click", resetMenuForm);
ui.weatherResetBtn.addEventListener("click", resetWeatherForm);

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
