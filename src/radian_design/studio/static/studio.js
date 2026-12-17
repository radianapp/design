"use strict";

const state = {
  design: null,
  markdown: "",
  lintReport: null,
  previewMode: "light",
  activeCase: "token-sheet",
  stressMode: "normal",
  viewport: "1440",
  syncTimer: null,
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

async function loadHubData() {
  const resp = await fetch("/api/projects/recent");
  if (!resp.ok) return;
  const data = await resp.json();

  const gallery = qs("#preset-gallery");
  gallery.innerHTML = "";
  loadGoogleFontsForDesign({
    font_sans: "Inter, Plus Jakarta Sans, DM Sans, Outfit",
    font_display: "Playfair Display, Source Sans 3",
  });
  data.presets.forEach((p) => {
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

  const recentBox = qs("#recent-projects-container");
  if (!data.recent_projects.length) {
    recentBox.innerHTML = `<p class="muted" style="padding:16px;">No recent local projects yet. Start from scratch, import a file, or pick a preset above.</p>`;
  } else {
    const rows = data.recent_projects
      .map(
        (r) => `<tr><td><strong>${r.name}</strong></td><td><code>${r.design_md_path}</code></td><td>${r.lint_error_count} errors</td></tr>`
      )
      .join("");
    recentBox.innerHTML = `<table class="recent-table"><thead><tr><th>Name</th><th>Path</th><th>Lint</th></tr></thead><tbody>${rows}</tbody></table>`;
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
  const openCreateModal = (tabName = "scratch") => {
    qs("#modal-create").classList.remove("hidden");
    document.querySelectorAll("[data-create-panel]").forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.createPanel === tabName);
    });
    ["scratch", "import", "extract"].forEach((name) => {
      const panel = qs(`#create-panel-${name}`);
      if (panel) panel.classList.toggle("hidden", name !== tabName);
    });
  };

  const openInfoPage = (pageName) => {
    qs("#scr-hub").classList.add("hidden");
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
    qs("#scr-info").classList.add("hidden");
    qs("#scr-hub").classList.remove("hidden");
    qs("#workspace-topbar-actions").classList.add("hidden");
    qs("#hub-topbar-actions").classList.remove("hidden");
    qs("#workspace-project-name").classList.add("hidden");
    loadHubData();
  };

  qs("#btn-home").addEventListener("click", goHome);
  qs("#btn-info-back").addEventListener("click", goHome);
  qs("#btn-open-create-top").addEventListener("click", () => openCreateModal("scratch"));
  qs("#btn-hero-create").addEventListener("click", () => openCreateModal("scratch"));
  qs("#btn-close-create").addEventListener("click", () => qs("#modal-create").classList.add("hidden"));

  document.querySelectorAll(".open-create-tab").forEach((btn) => {
    btn.addEventListener("click", () => openCreateModal(btn.dataset.createTab || "scratch"));
  });
  document.querySelectorAll("[data-create-panel]").forEach((btn) => {
    btn.addEventListener("click", () => openCreateModal(btn.dataset.createPanel || "scratch"));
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
        : "Instant Live Preview (Header, Hero, How It Works, Paket, About, FAQ)";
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
    const resp = await fetch("/api/export", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ target_dir: qs("#export-target-dir").value || ".", formats: checked }),
    });
    const data = await resp.json();
    qs("#export-result-msg").textContent = resp.ok
      ? `Exported ${data.written_files.length} file(s).`
      : data.detail || "Export failed.";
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
