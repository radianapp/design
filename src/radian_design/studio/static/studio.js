"use strict";

const STUDIO_I18N = {
  en: {
    nav_curated: "Curated Presets",
    nav_projects: "Recent Projects",
    nav_about: "About & Contact",
    nav_privacy: "Privacy",
    nav_terms: "Terms",
    btn_create: "Create DESIGN.md",
    btn_explore: "Explore Curated Presets",
    hero_badge: "Open Source • MIT License • Local-First",
    hero_title: "Stop AI Slop. Give Your Coding Agent a Real Visual Contract.",
    hero_lead: "AI coding agents write fast code, yet without a structured DESIGN.md, every new screen drifts in color, contrast, and spacing. Radian Design turns raw hex ideas or screenshots into deterministic OKLCH palettes, stress-tests them across 5 live UI specimens, and exports clean tokens—100% locally on your machine.",
    card1_t: "New from Scratch + OKLCH",
    card1_d: "Start with 1 primary and 1 neutral color. Compute 16 accessible Light & Dark tokens in < 100 ms.",
    card1_cta: "Open OKLCH Wizard",
    card2_t: "Import DESIGN.md / Code",
    card2_d: "Load an existing DESIGN.md, theme.css, or W3C tokens.json.",
    card3_t: "Extract from Image",
    card3_d: "Extract dominant hex & area ratios via Pillow, then enrich typography & rules via Vision AI.",
    how_title: "How to Use (3 Simple Steps)",
    how_sub: "Designed so anyone—even non-designers—can build consistent UI rules.",
    step1_t: "1. Pick 1 Color or Upload Image",
    step1_d: "Choose a primary color or screenshot. Radian automatically builds Light & Dark palettes.",
    step2_t: "2. Preview & Auto-Fix Contrast",
    step2_d: "Test on 5 real page layouts and fix unreadable text colors with one click.",
    step3_t: "3. Export or Copy AI Prompt",
    step3_d: "Save CSS/Tailwind files or copy the AI Prompt directly into your coding assistant.",
    inst_title: "Beginner Installation Guide (Step-by-Step)",
    inst_sub: "New to Python or uv? Follow these 3 easy steps on your computer:",
    inst_s1: "Step 1: Install uv (fast Python tool manager, 1x setup)",
    inst_s2: "Step 2: Clone repository & install via uv tool",
    inst_s3: "Step 3: Open Studio in your browser",
    start_design_title: "Start Designing Now",
    start_design_sub: "Pick one of the 3 entry points below to open the Studio Workspace.",
    recent_title: "Recent Local Projects",
    recent_sub: "Your recently opened local DESIGN.md workspaces stored safely on this machine.",
    curated_title: "Curated Visual Presets",
    curated_sub: "Live miniature previews — click any preset to inspect and customize in Studio.",
    modal_create_title: "Create New DESIGN.md (OKLCH)",
  },
  id: {
    nav_curated: "Preset Kurasi",
    nav_projects: "Proyek Lokal",
    nav_about: "Tentang & Kontak",
    nav_privacy: "Privasi",
    nav_terms: "Ketentuan",
    btn_create: "Buat DESIGN.md",
    btn_explore: "Jelajahi Preset Kurasi",
    hero_badge: "Open Source • Lisensi MIT • 100% Local-First",
    hero_title: "Hentikan AI Slop. Beri Coding Agent Anda Kontrak Visual Nyata.",
    hero_lead: "AI coding agent cepat menulis kode, namun tanpa DESIGN.md yang terstruktur, setiap layar berubah-ubah warna, kontras, dan jaraknya. Radian Design mengubah ide hex atau screenshot menjadi palet OKLCH deterministik, mengujinya di 5 studi kasus nyata, dan mengekspor token bersih—100% lokal di mesin Anda.",
    card1_t: "Mulai dari Nol + OKLCH",
    card1_d: "Masukkan 1 warna primer & 1 netral. Hitung 16 token Light & Dark aksesibel dalam < 100 ms.",
    card1_cta: "Buka Wizard OKLCH",
    card2_t: "Impor DESIGN.md / Kode",
    card2_d: "Muat file DESIGN.md, theme.css, atau W3C tokens.json yang sudah ada.",
    card3_t: "Ekstrak dari Gambar",
    card3_d: "Ekstrak hex dominan & rasio area lewat Pillow, lalu lengkapi tipografi & aturan via Vision AI.",
    how_title: "Cara Penggunaan (3 Langkah Mudah)",
    how_sub: "Dirancang agar siapa saja—termasuk non-desainer—bisa membuat aturan UI yang konsisten.",
    step1_t: "1. Pilih 1 Warna atau Unggah Gambar",
    step1_d: "Pilih warna utama atau screenshot. Radian otomatis menyusun palet Light & Dark.",
    step2_t: "2. Uji Tampilan & Perbaiki Kontras",
    step2_d: "Coba langsung di 5 layout nyata dan perbaiki teks buram dengan satu klik.",
    step3_t: "3. Ekspor Kode atau Salin Prompt AI",
    step3_d: "Simpan file CSS/Tailwind atau salin Prompt AI langsung ke asisten coding Anda.",
    inst_title: "Panduan Instalasi Pemula (Langkah demi Langkah)",
    inst_sub: "Belum pernah memakai Python atau uv? Ikuti 3 langkah mudah berikut:",
    inst_s1: "Langkah 1: Pasang uv (pengelola alat Python super cepat, cukup 1x)",
    inst_s2: "Langkah 2: Clone repositori & instal via uv tool",
    inst_s3: "Langkah 3: Jalankan Studio di browser Anda",
    start_design_title: "Mulai Desain Sekarang",
    start_design_sub: "Pilih salah satu dari 3 pintu masuk di bawah untuk membuka Studio Workspace.",
    recent_title: "Proyek Lokal Terbaru",
    recent_sub: "Daftar proyek DESIGN.md lokal yang baru Anda buka di komputer ini.",
    curated_title: "Galeri Preset Kurasi",
    curated_sub: "Pratinjau mini langsung — klik preset mana saja untuk dikustomisasi di Studio.",
    modal_create_title: "Buat DESIGN.md Baru (OKLCH)",
  },
};

const state = {
  design: null,
  markdown: "",
  lintReport: null,
  previewMode: "light",
  activeCase: "token-sheet",
  stressMode: "normal",
  viewport: "1440",
  syncTimer: null,
  lang: localStorage.getItem("radian_lang") || "en",
  presets: [],
  curatedCategory: "All",
  googleFonts: [
    "Figtree", "Inter", "Plus Jakarta Sans", "DM Sans", "Space Grotesk",
    "Manrope", "Outfit", "Source Sans 3", "Playfair Display", "Merriweather",
    "JetBrains Mono", "IBM Plex Mono",
  ],
};

const qs = (sel) => document.querySelector(sel);

let toastTimer = null;
function showToast(message) {
  const el = qs("#studio-toast");
  if (!el) return;
  if (!message) {
    el.classList.add("hidden");
    return;
  }
  el.textContent = message;
  el.classList.remove("hidden");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.add("hidden"), 3200);
}

function showBanner(message, isInfo = false) {
  const banner = qs("#global-banner");
  if (!message) {
    banner.classList.add("hidden");
    return;
  }
  banner.textContent = message;
  banner.className = isInfo ? "banner info" : "banner";
}

function applyWorkspacePayload(payload) {
  state.design = payload.design;
  state.markdown = payload.markdown;
  state.lintReport = payload.lint_report;

  qs("#scr-hub").classList.add("hidden");
  qs("#scr-curated")?.classList.add("hidden");
  qs("#scr-projects")?.classList.add("hidden");
  qs("#scr-info").classList.add("hidden");
  qs("#modal-create").classList.add("hidden");
  qs("#scr-workspace").classList.remove("hidden");
  qs("#hub-topbar-actions").classList.add("hidden");
  qs("#workspace-topbar-actions").classList.remove("hidden");
  qs("#workspace-project-name").classList.remove("hidden");
  qs("#workspace-project-name").textContent = state.design.name;

  renderTopbarLint();
  renderVisualEditor();
  qs("#ws-markdown-editor").value = state.markdown;
  applyLiveCssVariables();
  renderSpecimenPlaceholder();
}

function renderTopbarLint() {
  const pill = qs("#lint-status-pill");
  const err = state.lintReport?.error_count ?? 0;
  const warn = state.lintReport?.warning_count ?? 0;
  pill.textContent = `${err} Error${err === 1 ? "" : "s"} • ${warn} Warning${warn === 1 ? "" : "s"}`;
  pill.style.background = err > 0 ? "#fee2e2" : warn > 0 ? "#fef3c7" : "#dcfce7";
  pill.style.color = err > 0 ? "#991b1b" : warn > 0 ? "#92400e" : "#166534";
}

const SYSTEM_FONTS = new Set([
  "system-ui", "-apple-system", "sans-serif", "serif", "monospace", "ui-monospace", "arial", "georgia",
]);

function loadGoogleFontsForDesign(typo) {
  const linkEl = qs("#radian-google-fonts");
  if (!linkEl || !typo) return;
  const rawList = [typo.font_display, typo.font_sans, typo.font_mono].filter(Boolean);
  const families = new Set();
  rawList.forEach((stack) => {
    stack.split(",").forEach((part) => {
      const clean = part.trim().replaceAll('"', "").replaceAll("'", "");
      if (clean && !SYSTEM_FONTS.has(clean.toLowerCase())) {
        families.add(clean);
      }
    });
  });
  if (!families.size) return;
  const query = [...families]
    .slice(0, 4)
    .map((f) => `family=${encodeURIComponent(f)}:wght@400;500;600;700`)
    .join("&");
  const href = `https://fonts.googleapis.com/css2?${query}&display=swap`;
  if (linkEl.getAttribute("href") !== href) {
    linkEl.setAttribute("href", href);
  }
}

function applyLiveCssVariables() {
  const frame = qs("#specimen-frame");
  if (!state.design || !frame) return;
  const palette = state.design.colors[state.previewMode];
  Object.entries(palette).forEach(([role, val]) => {
    frame.style.setProperty(`--color-${role.replaceAll("_", "-")}`, val);
  });
  loadGoogleFontsForDesign(state.design.typography);
  frame.style.setProperty("--font-sans", state.design.typography.font_sans);
  frame.style.setProperty(
    "--font-display",
    state.design.typography.font_display || state.design.typography.font_sans
  );
  frame.style.setProperty("--font-mono", state.design.typography.font_mono);
  frame.style.setProperty("--radius-md", state.design.tokens.radius.md || "8px");
  frame.dataset.theme = state.previewMode;
}

function populateFontSelects() {
  const filter = (qs("#ws-font-search")?.value || "").trim().toLowerCase();
  const displaySel = qs("#ws-font-display");
  const sansSel = qs("#ws-font-sans");
  if (!displaySel || !sansSel) return;

  const currentDisplay = (
    state.design?.typography?.font_display ||
    state.design?.typography?.font_sans ||
    "Plus Jakarta Sans"
  )
    .split(",")[0]
    .trim();
  const currentSans = (state.design?.typography?.font_sans || "Inter")
    .split(",")[0]
    .trim();

  const filtered = filter
    ? state.googleFonts.filter((f) => f.toLowerCase().includes(filter))
    : state.googleFonts;

  const fill = (sel, currentVal) => {
    const prev = sel.value;
    sel.innerHTML = "";
    const topItems = filtered.slice(0, 400);
    const items = !currentVal || topItems.includes(currentVal) ? topItems : [currentVal, ...topItems];
    items.forEach((family) => {
      const opt = document.createElement("option");
      opt.value = family;
      opt.textContent = family;
      sel.appendChild(opt);
    });
    sel.value = currentVal || prev || items[0] || "Inter";
  };

  fill(displaySel, currentDisplay);
  fill(sansSel, currentSans);
}

function renderVisualEditor() {
  if (!state.design) return;
  const modeColors = state.design.colors[state.previewMode];
  qs("#ws-mode-label").textContent = state.previewMode === "light" ? "Light" : "Dark";
  qs("#ws-primary-color").value = modeColors.primary;
  qs("#ws-primary-hex").value = modeColors.primary;
  populateFontSelects();
  qs("#ws-atmosphere").value = state.design.atmosphere || "";

  const radiusNum = parseInt(state.design.tokens.radius.md || "8", 10) || 8;
  qs("#ws-radius-slider").value = String(radiusNum);
  qs("#ws-radius-label").textContent = `${radiusNum}px`;

  const tokenList = qs("#semantic-token-list");
  tokenList.innerHTML = "";
  Object.entries(modeColors).forEach(([role, hexVal]) => {
    const item = document.createElement("label");
    item.className = "token-item";
    const picker = document.createElement("input");
    picker.type = "color";
    picker.value = hexVal;
    picker.addEventListener("input", (e) => {
      state.design.colors[state.previewMode][role] = e.target.value.toUpperCase();
      applyLiveCssVariables();
      scheduleSyncDesign();
    });
    const span = document.createElement("span");
    span.textContent = role.replaceAll("_", "-");
    item.append(picker, span);
    tokenList.appendChild(item);
  });

  const wcagList = qs("#wcag-score-list");
  wcagList.innerHTML = "";
  const scores = (state.lintReport?.contrast_scores || []).filter(
    (s) => s.mode === state.previewMode
  );
  scores.forEach((s) => {
    const row = document.createElement("div");
    row.className = "wcag-row";
    const badgeClass = s.passes_aaa ? "badge-green" : s.passes_aa ? "badge-blue" : "badge-red";
    const label = s.passes_aaa ? "AAA" : s.passes_aa ? "AA" : "FAIL";
    row.innerHTML = `<span>${s.fg_role} / ${s.bg_role}</span><span class="badge ${badgeClass}">${label} ${s.ratio}:1</span>`;
    wcagList.appendChild(row);
  });
}

function renderSpecimenPlaceholder() {
  const frame = qs("#specimen-frame");
  if (!state.design || !frame) return;
  frame.classList.toggle("viewport-390", state.viewport === "390");
  if (typeof window.renderSpecimenCase === "function") {
    frame.innerHTML = window.renderSpecimenCase(
      state.design,
      state.previewMode,
      state.activeCase,
      state.stressMode,
      state.markdown
    );
  }
}

function scheduleSyncDesign() {
  clearTimeout(state.syncTimer);
  state.syncTimer = setTimeout(async () => {
    const resp = await fetch("/api/projects/current", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ design: state.design }),
    });
    if (resp.ok) {
      const payload = await resp.json();
      state.markdown = payload.markdown;
      state.lintReport = payload.lint_report;
      qs("#ws-markdown-editor").value = state.markdown;
      renderTopbarLint();
      renderVisualEditor();
      renderSpecimenPlaceholder();
    }
  }, 60);
}

function renderCuratedGallery() {
  const gallery = qs("#preset-gallery");
  if (!gallery) return;
  const query = (qs("#curated-search")?.value || "").trim().toLowerCase();
  const categories = ["All", ...new Set(state.presets.map((p) => p.category))];

  const filterBox = qs("#curated-filters");
  if (filterBox) {
    filterBox.innerHTML = "";
    categories.forEach((cat) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = `case-tab ${state.curatedCategory === cat ? "active" : ""}`;
      btn.textContent = cat;
      btn.addEventListener("click", () => {
        state.curatedCategory = cat;
        renderCuratedGallery();
      });
      filterBox.appendChild(btn);
    });
  }

  gallery.innerHTML = "";
  loadGoogleFontsForDesign({
    font_sans: "Inter, Plus Jakarta Sans, DM Sans, Outfit",
    font_display: "Playfair Display, Source Sans 3",
  });

  state.presets
    .filter((p) => {
      const matchCat = state.curatedCategory === "All" || p.category === state.curatedCategory;
      const matchQ =
        !query ||
        p.title.toLowerCase().includes(query) ||
        p.tagline.toLowerCase().includes(query) ||
        p.category.toLowerCase().includes(query);
      return matchCat && matchQ;
    })
    .forEach((p) => {
      const mode = p.default_mode === "dark" ? "dark" : "light";
      const c = p.colors[mode];
      const fontName = p.typography.font_sans.split(",")[0];
      const card = document.createElement("article");
      card.className = "preset-card";
      card.innerHTML = `
        <div class="preset-thumb" style="background:${c.background};color:${c.on_background};font-family:'${fontName}', sans-serif;">
          <div class="preset-thumb-bar">
            <span style="font-weight:700;font-size:11px;opacity:0.85;">${p.category}</span>
            <span class="preset-thumb-pill" style="background:${c.primary};color:${c.on_primary};border-radius:${p.radius_md};">CTA</span>
          </div>
          <div style="font-size:16px;font-weight:700;line-height:1.15;margin:4px 0;">${p.title}</div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;">
            <div class="preset-thumb-card" style="background:${c.surface};color:${c.on_surface};border-color:${c.border};border-radius:${p.radius_md};font-size:10px;">
              <strong style="color:${c.primary};">99.9%</strong><br>Metric
            </div>
            <div class="preset-thumb-card" style="background:${c.surface_variant};color:${c.on_surface_variant};border-color:${c.border};border-radius:${p.radius_md};font-size:10px;">
              ${fontName}<br>${p.radius_md}
            </div>
          </div>
        </div>
        <div class="preset-body">
          <strong style="font-size:14px;">${p.title}</strong>
          <span class="muted">${p.tagline}</span>
          <div class="preset-swatches">
            <span class="swatch-dot" style="background:${c.primary}"></span>
            <span class="swatch-dot" style="background:${c.surface}"></span>
            <span class="swatch-dot" style="background:${c.secondary}"></span>
            <span class="swatch-dot" style="background:${c.on_surface}"></span>
          </div>
        </div>
      `;
      card.addEventListener("click", () => openPreset(p.id));
      gallery.appendChild(card);
    });
}

async function loadHubData() {
  const resp = await fetch("/api/projects/recent");
  if (!resp.ok) return;
  const data = await resp.json();
  state.presets = data.presets || [];
  renderCuratedGallery();

  const recentBox = qs("#recent-projects-container");
  if (!data.recent_projects.length) {
    recentBox.innerHTML = `<p class="muted" style="padding:16px;">No recent local projects yet. Export or open a local DESIGN.md to save it here.</p>`;
  } else {
    const rows = data.recent_projects
      .map(
        (r) => `<tr>
          <td><strong>${r.name}</strong></td>
          <td><code>${r.design_md_path}</code></td>
          <td><span class="badge ${r.lint_error_count > 0 ? "badge-red" : "badge-green"}">${r.lint_error_count} errors</span></td>
          <td style="text-align:right;white-space:nowrap;">
            <button class="btn btn-secondary btn-xs recent-open-btn" data-path="${r.design_md_path}" type="button">Open</button>
            <button class="btn btn-secondary btn-xs recent-del-btn" data-id="${r.id}" type="button" style="color:#b91c1c;">Delete</button>
          </td>
        </tr>`
      )
      .join("");
    recentBox.innerHTML = `<table class="recent-table"><thead><tr><th>Name</th><th>Path</th><th>Lint</th><th></th></tr></thead><tbody>${rows}</tbody></table>`;

    recentBox.querySelectorAll(".recent-open-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const resp = await fetch("/api/projects/open", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ path: btn.dataset.path }),
        });
        if (resp.ok) applyWorkspacePayload(await resp.json());
        else showBanner("Could not open local project path.");
      });
    });

    recentBox.querySelectorAll(".recent-del-btn").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const resp = await fetch(`/api/projects/recent/${btn.dataset.id}`, { method: "DELETE" });
        if (resp.ok) {
          showToast("✓ Project removed from local history.");
          loadHubData();
        }
      });
    });
  }
}

async function openPreset(presetId) {
  showBanner("Loading preset...", true);
  const resp = await fetch("/api/projects/open", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ preset_id: presetId }),
  });
  showBanner("");
  if (resp.ok) applyWorkspacePayload(await resp.json());
}

async function refreshExportPreview() {
  const checked = [...document.querySelectorAll('input[name="fmt"]:checked')].map((el) => el.value);
  if (!checked.length) {
    qs("#export-code-preview").textContent = "Select at least 1 format.";
    return;
  }
  const resp = await fetch("/api/export", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ formats: checked, preview_only: true }),
  });
  if (resp.ok) {
    const data = await resp.json();
    const firstKey = Object.keys(data.previews)[0];
    qs("#export-code-preview").textContent = data.previews[firstKey] || "";
  }
}

async function fetchGoogleFontsCatalog() {
  const statusEl = qs("#ws-fonts-status");
  if (statusEl) statusEl.textContent = "Fetching Google Fonts catalog...";
  try {
    const resp = await fetch("/api/fonts/google");
    if (!resp.ok) return;
    const data = await resp.json();
    if (Array.isArray(data.fonts) && data.fonts.length) {
      state.googleFonts = data.fonts.map((item) => item.family);
      populateFontSelects();
    }
    if (statusEl) {
      statusEl.textContent = `${data.count} Google Fonts loaded (${data.source === "offline_fallback" ? "offline" : "live"}).`;
    }
  } catch {
    if (statusEl) statusEl.textContent = "Using built-in Google Fonts presets.";
  }
}

function bindEvents() {
  const applyLanguage = () => {
    const dict = STUDIO_I18N[state.lang] || STUDIO_I18N.en;
    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const k = el.getAttribute("data-i18n");
      if (dict[k]) el.textContent = dict[k];
    });
    const langBtn = qs("#btn-lang-toggle");
    if (langBtn) langBtn.textContent = state.lang === "id" ? "EN" : "ID";
  };

  const openCreateModal = () => {
    qs("#modal-create").classList.remove("hidden");
  };

  const openCuratedPage = () => {
    qs("#scr-hub").classList.add("hidden");
    qs("#scr-workspace").classList.add("hidden");
    qs("#scr-projects")?.classList.add("hidden");
    qs("#scr-info").classList.add("hidden");
    qs("#scr-curated")?.classList.remove("hidden");
    renderCuratedGallery();
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const openProjectsPage = () => {
    qs("#scr-hub").classList.add("hidden");
    qs("#scr-workspace").classList.add("hidden");
    qs("#scr-curated")?.classList.add("hidden");
    qs("#scr-info").classList.add("hidden");
    qs("#scr-projects")?.classList.remove("hidden");
    loadHubData();
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const openInfoPage = (pageName) => {
    qs("#scr-hub").classList.add("hidden");
    qs("#scr-curated")?.classList.add("hidden");
    qs("#scr-projects")?.classList.add("hidden");
    qs("#scr-workspace").classList.add("hidden");
    qs("#scr-info").classList.remove("hidden");
    ["about", "privacy", "terms"].forEach((name) => {
      const art = qs(`#info-${name}`);
      if (art) art.classList.toggle("hidden", name !== pageName);
    });
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const goHome = () => {
    qs("#scr-workspace").classList.add("hidden");
    qs("#scr-curated")?.classList.add("hidden");
    qs("#scr-projects")?.classList.add("hidden");
    qs("#scr-info").classList.add("hidden");
    qs("#scr-hub").classList.remove("hidden");
    qs("#workspace-topbar-actions").classList.add("hidden");
    qs("#hub-topbar-actions").classList.remove("hidden");
    qs("#workspace-project-name").classList.add("hidden");
    loadHubData();
  };

  qs("#btn-home").addEventListener("click", goHome);
  qs("#btn-info-back").addEventListener("click", goHome);
  qs("#btn-curated-back")?.addEventListener("click", goHome);
  qs("#btn-projects-back")?.addEventListener("click", goHome);
  qs("#btn-projects-new")?.addEventListener("click", openCreateModal);
  qs("#btn-open-create-top").addEventListener("click", openCreateModal);
  qs("#btn-hero-create").addEventListener("click", openCreateModal);
  qs("#btn-open-scratch")?.addEventListener("click", openCreateModal);
  qs("#btn-hero-curated")?.addEventListener("click", openCuratedPage);
  qs("#btn-hero-projects")?.addEventListener("click", openProjectsPage);
  qs("#curated-search")?.addEventListener("input", renderCuratedGallery);
  qs("#btn-close-create").addEventListener("click", () => qs("#modal-create").classList.add("hidden"));
  qs("#btn-lang-toggle")?.addEventListener("click", () => {
    state.lang = state.lang === "id" ? "en" : "id";
    localStorage.setItem("radian_lang", state.lang);
    applyLanguage();
  });

  qs("#nav-curated")?.addEventListener("click", (e) => {
    e.preventDefault();
    openCuratedPage();
  });
  qs("#ft-curated")?.addEventListener("click", (e) => {
    e.preventDefault();
    openCuratedPage();
  });
  qs("#nav-projects")?.addEventListener("click", (e) => {
    e.preventDefault();
    openProjectsPage();
  });
  qs("#ft-projects")?.addEventListener("click", (e) => {
    e.preventDefault();
    openProjectsPage();
  });

  ["about", "privacy", "terms"].forEach((page) => {
    qs(`#nav-${page}`)?.addEventListener("click", (e) => {
      e.preventDefault();
      openInfoPage(page);
    });
    qs(`#ft-${page}`)?.addEventListener("click", (e) => {
      e.preventDefault();
      openInfoPage(page);
    });
  });

  applyLanguage();

  qs("#hub-primary-color").addEventListener("input", (e) => {
    qs("#hub-primary-hex").value = e.target.value.toUpperCase();
  });
  qs("#hub-neutral-color").addEventListener("input", (e) => {
    qs("#hub-neutral-hex").value = e.target.value.toUpperCase();
  });

  qs("#btn-generate-ramp").addEventListener("click", async () => {
    const resp = await fetch("/api/tokens/oklch-ramp", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: qs("#hub-name").value || "Untitled",
        primary_hex: qs("#hub-primary-hex").value,
        neutral_hex: qs("#hub-neutral-hex").value,
      }),
    });
    if (!resp.ok) {
      showBanner("Invalid hex color provided.");
      return;
    }
    showBanner("");
    applyWorkspacePayload(await resp.json());
  });

  qs("#import-file-input").addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const text = await file.text();
    const fmt = file.name.endsWith(".css")
      ? "theme-css"
      : file.name.endsWith(".json")
      ? "tokens-json"
      : "design-md";
    const resp = await fetch("/api/projects/open", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content: text, source_format: fmt }),
    });
    if (resp.ok) applyWorkspacePayload(await resp.json());
  });

  qs("#btn-import-path").addEventListener("click", async () => {
    const path = qs("#import-local-path").value.trim();
    if (!path) return;
    const resp = await fetch("/api/projects/open", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ path }),
    });
    if (!resp.ok) {
      showBanner("Could not open local file path.");
      return;
    }
    showBanner("");
    applyWorkspacePayload(await resp.json());
  });

  qs("#extract-image-input").addEventListener("change", async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    showBanner("Extracting palette with Pillow & Vision AI...", true);
    const form = new FormData();
    form.append("file", file);
    const resp = await fetch("/api/extract/image", { method: "POST", body: form });
    const data = await resp.json();
    if (!resp.ok) {
      showBanner(data.detail || "Image extraction failed.");
      return;
    }
    showBanner(data.ai_error ? `Pillow palette extracted (Vision AI fallback: ${data.ai_error})` : "");
    applyWorkspacePayload(data);
    showToast(
      data.used_vision_ai
        ? "✓ Palette & metadata extracted with Pillow + Vision AI!"
        : "✓ Palette extracted with Pillow (deterministic)."
    );
  });

  qs("#btn-ws-ramp").addEventListener("click", async () => {
    const resp = await fetch("/api/tokens/oklch-ramp", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        primary_hex: qs("#ws-primary-hex").value,
        neutral_hex: qs("#ws-neutral-hex").value,
      }),
    });
    if (resp.ok) applyWorkspacePayload(await resp.json());
  });

  qs("#ws-primary-color").addEventListener("input", (e) => {
    qs("#ws-primary-hex").value = e.target.value.toUpperCase();
  });
  qs("#ws-neutral-color").addEventListener("input", (e) => {
    qs("#ws-neutral-hex").value = e.target.value.toUpperCase();
  });

  qs("#btn-auto-fix").addEventListener("click", async () => {
    const resp = await fetch("/api/tokens/auto-fix", { method: "POST" });
    if (resp.ok) applyWorkspacePayload(await resp.json());
  });

  qs("#ws-radius-slider").addEventListener("input", (e) => {
    const px = `${e.target.value}px`;
    qs("#ws-radius-label").textContent = px;
    state.design.tokens.radius.md = px;
    applyLiveCssVariables();
    renderSpecimenPlaceholder();
    scheduleSyncDesign();
  });

  qs("#btn-fetch-fonts").addEventListener("click", fetchGoogleFontsCatalog);
  qs("#ws-font-search").addEventListener("input", populateFontSelects);

  qs("#ws-font-display").addEventListener("change", (e) => {
    state.design.typography.font_display = e.target.value.trim() || null;
    applyLiveCssVariables();
    renderSpecimenPlaceholder();
    scheduleSyncDesign();
  });

  qs("#ws-font-sans").addEventListener("change", (e) => {
    const family = e.target.value.trim() || "Inter";
    state.design.typography.font_sans = `${family}, system-ui, sans-serif`;
    applyLiveCssVariables();
    renderSpecimenPlaceholder();
    scheduleSyncDesign();
  });

  qs("#ws-atmosphere").addEventListener("change", (e) => {
    state.design.atmosphere = e.target.value;
    renderSpecimenPlaceholder();
    scheduleSyncDesign();
  });

  qs("#tab-visual").addEventListener("click", () => {
    qs("#tab-visual").classList.add("active");
    qs("#tab-markdown").classList.remove("active");
    qs("#panel-visual").classList.remove("hidden");
    qs("#panel-markdown").classList.add("hidden");
  });

  qs("#tab-markdown").addEventListener("click", () => {
    qs("#tab-markdown").classList.add("active");
    qs("#tab-visual").classList.remove("active");
    qs("#panel-markdown").classList.remove("hidden");
    qs("#panel-visual").classList.add("hidden");
  });

  qs("#ws-markdown-editor").addEventListener("input", (e) => {
    clearTimeout(state.syncTimer);
    qs("#md-sync-badge").textContent = "Syncing...";
    state.syncTimer = setTimeout(async () => {
      const resp = await fetch("/api/projects/current", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ markdown: e.target.value }),
      });
      if (resp.ok) {
        const payload = await resp.json();
        state.design = payload.design;
        state.lintReport = payload.lint_report;
        qs("#md-sync-badge").textContent = "Synced";
        renderTopbarLint();
        renderVisualEditor();
        applyLiveCssVariables();
        renderSpecimenPlaceholder();
      }
    }, 120);
  });

  qs("#btn-theme-toggle").addEventListener("click", () => {
    state.previewMode = state.previewMode === "light" ? "dark" : "light";
    qs("#btn-theme-toggle").textContent = state.previewMode === "light" ? "Dark Mode" : "Light Mode";
    renderVisualEditor();
    applyLiveCssVariables();
    renderSpecimenPlaceholder();
  });

  const runLivePreview = async (forceRegenerate = false) => {
    if (!state.design) return;
    const overlay = qs("#modal-live-preview");
    const loading = qs("#live-preview-loading");
    const iframe = qs("#live-preview-iframe");
    const badge = qs("#live-preview-badge");
    const regenBtn = qs("#btn-regen-preview");

    overlay.classList.remove("hidden");
    loading.classList.remove("hidden");
    iframe.classList.add("hidden");
    badge.textContent = forceRegenerate ? "Generating with AI..." : "Loading preview...";
    regenBtn.disabled = true;
    regenBtn.innerHTML = forceRegenerate
      ? `<span class="spinner"></span> Generating...`
      : "Regenerate with AI";

    try {
      const resp = await fetch("/api/ai/live-preview", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          case_study: state.activeCase,
          mode: state.previewMode,
          force_regenerate: forceRegenerate,
        }),
      });
      const data = await resp.json();
      iframe.srcdoc = data.html || "";
      badge.textContent = data.used_ai
        ? data.cached
          ? "AI Preview (Cached • Instant)"
          : "AI-Generated Live Preview"
        : data.ai_error
        ? `Fallback Preview (${data.ai_error})`
        : "Instant Live Preview (Header, Hero, How It Works, Paket, About, FAQ)";
      if (forceRegenerate) {
        showToast(
          data.used_ai
            ? "✓ Live Preview generated with AI & cached!"
            : `AI fallback: ${data.ai_error || "using deterministic preview"}`
        );
      }
    } finally {
      loading.classList.add("hidden");
      iframe.classList.remove("hidden");
      regenBtn.disabled = false;
      regenBtn.textContent = "Regenerate with AI";
    }
  };

  qs("#btn-live-preview").addEventListener("click", () => runLivePreview(false));
  qs("#btn-regen-preview").addEventListener("click", () => runLivePreview(true));
  qs("#btn-close-preview").addEventListener("click", () => {
    qs("#modal-live-preview").classList.add("hidden");
  });

  qs("#btn-copy-prompt").addEventListener("click", async () => {
    if (!state.design) return;
    const btn = qs("#btn-copy-prompt");
    btn.disabled = true;
    btn.innerHTML = `<span class="spinner"></span> Generating...`;
    try {
      const resp = await fetch("/api/ai/generate-prompt", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ case_study: state.activeCase, mode: state.previewMode }),
      });
      const data = await resp.json();
      await navigator.clipboard.writeText(data.prompt || state.markdown);
      showToast(
        data.used_ai
          ? "✓ AI-crafted Prompt (+ DESIGN.md) disalin ke clipboard!"
          : "✓ Prompt (+ DESIGN.md) disalin ke clipboard (fallback deterministik)."
      );
    } finally {
      btn.disabled = false;
      btn.textContent = "Copy AI Prompt";
    }
  });

  qs("#vp-1440").addEventListener("click", () => {
    state.viewport = "1440";
    qs("#vp-1440").classList.add("active");
    qs("#vp-390").classList.remove("active");
    renderSpecimenPlaceholder();
  });
  qs("#vp-390").addEventListener("click", () => {
    state.viewport = "390";
    qs("#vp-390").classList.add("active");
    qs("#vp-1440").classList.remove("active");
    renderSpecimenPlaceholder();
  });

  document.querySelectorAll(".case-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".case-tab").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.activeCase = btn.dataset.case || "token-sheet";
      renderSpecimenPlaceholder();
    });
  });

  qs("#stress-select").addEventListener("change", (e) => {
    state.stressMode = e.target.value || "normal";
    renderSpecimenPlaceholder();
  });

  qs("#tab-mobile-editor").addEventListener("click", () => {
    qs("#tab-mobile-editor").classList.add("active");
    qs("#tab-mobile-canvas").classList.remove("active");
    qs("#editor-pane").classList.remove("mobile-hidden");
    qs("#canvas-pane").classList.add("mobile-hidden");
  });
  qs("#tab-mobile-canvas").addEventListener("click", () => {
    qs("#tab-mobile-canvas").classList.add("active");
    qs("#tab-mobile-editor").classList.remove("active");
    qs("#canvas-pane").classList.remove("mobile-hidden");
    qs("#editor-pane").classList.add("mobile-hidden");
  });

  // Export Modal
  qs("#btn-open-export").addEventListener("click", () => {
    qs("#modal-export").classList.remove("hidden");
    refreshExportPreview();
  });
  qs("#btn-close-export").addEventListener("click", () => qs("#modal-export").classList.add("hidden"));
  qs("#btn-cancel-export").addEventListener("click", () => qs("#modal-export").classList.add("hidden"));
  document.querySelectorAll('input[name="fmt"]').forEach((cb) => {
    cb.addEventListener("change", refreshExportPreview);
  });
  qs("#btn-copy-stitch").addEventListener("click", async () => {
    await navigator.clipboard.writeText(state.markdown);
    qs("#export-result-msg").textContent = "Copied DESIGN.md for Google Stitch!";
  });
  qs("#btn-confirm-export").addEventListener("click", async () => {
    const checked = [...document.querySelectorAll('input[name="fmt"]:checked')].map((el) => el.value);
    if (!checked.length) {
      qs("#export-result-msg").textContent = "Select at least 1 export format.";
      return;
    }

    const btn = qs("#btn-confirm-export");
    btn.disabled = true;
    btn.innerHTML = `<span class="spinner"></span> Choosing folder...`;
    try {
      const pickResp = await fetch("/api/system/pick-folder", { method: "POST" });
      const pickData = pickResp.ok ? await pickResp.json() : { available: false };
      if (!pickData.path) {
        qs("#export-result-msg").textContent = pickData.cancelled
          ? "Export cancelled."
          : "No folder selected.";
        return;
      }

      btn.innerHTML = `<span class="spinner"></span> Exporting...`;
      const resp = await fetch("/api/export", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ target_dir: pickData.path, formats: checked }),
      });
      const data = await resp.json();
      if (resp.ok) {
        qs("#export-result-msg").textContent = "";
        qs("#modal-export").classList.add("hidden");
        const count = data.written_files.length;
        showToast(`✓ ${count} file berhasil disimpan di ${pickData.path}`, 5000);
        if (typeof showBanner === "function") {
          showBanner(`✓ ${count} file ekspor berhasil disimpan di folder: ${pickData.path}`, true);
        }
      } else {
        qs("#export-result-msg").textContent = data.detail || "Export failed.";
      }
    } finally {
      btn.disabled = false;
      btn.textContent = "Export Selected Files";
    }
  });

  const syncSettingsFields = (cfg = null) => {
    const provider = qs("#cfg-provider").value;
    const baseUrlField = qs("#cfg-base-url-field");
    const baseUrlLabel = qs("#cfg-base-url-label");
    const baseUrlInput = qs("#cfg-base-url");
    const apiKeyField = qs("#cfg-api-key-field");

    if (provider === "ollama") {
      baseUrlField.classList.remove("hidden");
      baseUrlLabel.textContent = "Ollama Base URL";
      if (cfg) baseUrlInput.value = cfg.ollama_base_url || "http://127.0.0.1:11434";
      else if (!baseUrlInput.value || baseUrlInput.value.includes("openai.com")) {
        baseUrlInput.value = "http://127.0.0.1:11434";
      }
      apiKeyField.classList.add("hidden");
    } else if (provider === "openai") {
      baseUrlField.classList.remove("hidden");
      baseUrlLabel.textContent = "OpenAI-Compatible Base URL";
      if (cfg) baseUrlInput.value = cfg.openai_base_url || "https://api.openai.com/v1";
      else if (!baseUrlInput.value || baseUrlInput.value.includes("11434")) {
        baseUrlInput.value = "https://api.openai.com/v1";
      }
      apiKeyField.classList.remove("hidden");
    } else {
      baseUrlField.classList.add("hidden");
      apiKeyField.classList.remove("hidden");
    }
  };

  const buildSettingsPayload = () => {
    const provider = qs("#cfg-provider").value;
    const baseUrl = qs("#cfg-base-url").value.trim();
    const rawKey = qs("#cfg-api-key").value.trim();
    return {
      ai_provider: provider,
      ai_model: qs("#cfg-model").value || "qwen2.5vl",
      ollama_base_url: provider === "ollama" && baseUrl ? baseUrl : "http://127.0.0.1:11434",
      openai_base_url: provider === "openai" && baseUrl ? baseUrl : "https://api.openai.com/v1",
      api_key: rawKey,
      api_key_ref: "",
      default_theme: "light",
    };
  };

  qs("#cfg-provider").addEventListener("change", () => syncSettingsFields());
  qs("#btn-toggle-key").addEventListener("click", () => {
    const input = qs("#cfg-api-key");
    const isHidden = input.type === "password";
    input.type = isHidden ? "text" : "password";
    qs("#btn-toggle-key").textContent = isHidden ? "Hide" : "Show";
  });

  // Settings Modal
  qs("#btn-open-settings").addEventListener("click", async () => {
    const resp = await fetch("/api/settings");
    if (resp.ok) {
      const cfg = await resp.json();
      qs("#cfg-provider").value = cfg.ai_provider;
      qs("#cfg-model").value = cfg.ai_model;
      qs("#cfg-api-key").value = cfg.api_key || (cfg.api_key_ref ? `ENV:${cfg.api_key_ref}` : "");
      syncSettingsFields(cfg);
    } else {
      syncSettingsFields();
    }
    qs("#cfg-test-status").textContent = "";
    qs("#modal-settings").classList.remove("hidden");
  });
  qs("#btn-test-byok").addEventListener("click", async () => {
    const statusEl = qs("#cfg-test-status");
    statusEl.textContent = "Testing connection...";
    statusEl.style.color = "var(--studio-muted)";
    const resp = await fetch("/api/settings/test", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(buildSettingsPayload()),
    });
    const data = await resp.json();
    statusEl.textContent = data.message || (data.valid ? "Valid" : "Failed");
    statusEl.style.color = data.valid ? "#15803d" : "#b91c1c";
    const listEl = qs("#cfg-model-list");
    listEl.innerHTML = "";
    (data.models || []).forEach((modelName) => {
      const opt = document.createElement("option");
      opt.value = modelName;
      listEl.appendChild(opt);
    });
    if (data.valid && data.models?.length && !data.models.includes(qs("#cfg-model").value)) {
      qs("#cfg-model").value = data.models[0];
    }
  });
  qs("#btn-close-settings").addEventListener("click", () => qs("#modal-settings").classList.add("hidden"));
  qs("#btn-cancel-settings").addEventListener("click", () => qs("#modal-settings").classList.add("hidden"));
  qs("#btn-save-settings").addEventListener("click", async () => {
    const resp = await fetch("/api/settings", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(buildSettingsPayload()),
    });
    if (resp.ok) qs("#modal-settings").classList.add("hidden");
  });
}

bindEvents();
loadHubData();
fetchGoogleFontsCatalog();
