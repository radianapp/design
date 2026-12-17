"use strict";

function getStressCopy(stressMode, design) {
  const brand = design?.name || "Nusantara Cloud";
  if (stressMode === "overflow") {
    return {
      title: `${brand} — Ultra-Long Enterprise Multi-Region Design System & Observability Workspace`,
      subtitle:
        "This intentionally verbose stress-test description verifies line wrapping, card height expansion, and zero horizontal overflow across 390px mobile viewports and desktop split panes.",
      cta: "Deploy Multi-Region Production Cluster Configuration",
      email: "architecture.reliability.engineering.lead@nusantara-enterprise-cloud.co.id",
      productTitle:
        "Mechanical Precision Ergonomic Studio Keyboard — Limited Edition Matte Anodized Aluminum",
      tableName: "prod-ap-southeast-3-kubernetes-primary-ingress-gateway-001",
    };
  }
  return {
    title: brand,
    subtitle:
      design?.atmosphere || "Crisp, accessible local-first interface tokens verified in real time.",
    cta: "Get Started",
    email: "dina@nusantara.dev",
    productTitle: "Radian Studio Mechanical Keyboard",
    tableName: "prod-jkt-cluster-01",
  };
}

function renderStressBanner(stressMode) {
  if (stressMode === "error") {
    return `<div class="sp-alert sp-alert-error">
      <strong>[Stress-Test Preview: Error State]</strong> Simulated validation error banner to test <code>--color-error</code> &amp; <code>--color-on-error</code> contrast.
    </div>`;
  }
  if (stressMode === "empty") {
    return `<div class="sp-empty-box">
      <div class="sp-empty-icon">∅</div>
      <h3 style="margin:0 0 6px;">No items in this view yet</h3>
      <p class="sp-muted" style="margin:0 0 14px;">Empty State preview: verify spacing, contrast, and primary CTA hierarchy when data is absent.</p>
      <button class="sp-btn sp-btn-primary" type="button">Create First Item</button>
    </div>`;
  }
  return "";
}

function isLightHex(hex) {
  const clean = (hex || "#FFFFFF").replace("#", "");
  if (clean.length !== 6) return true;
  const r = parseInt(clean.slice(0, 2), 16);
  const g = parseInt(clean.slice(2, 4), 16);
  const b = parseInt(clean.slice(4, 6), 16);
  return (0.299 * r + 0.587 * g + 0.114 * b) > 150;
}

function renderTokenSheet(design, mode, stressMode, markdownText = "") {
  const colors = design.colors[mode];
  const radius = design.tokens.radius.md || "8px";
  const copy = getStressCopy(stressMode, design);

  if (stressMode === "empty") {
    return renderStressBanner("empty");
  }

  const allColors =
    design.extra_colors && Object.keys(design.extra_colors).length > 0 && mode === "light"
      ? design.extra_colors
      : colors;

  const swatches = Object.entries(allColors)
    .map(([role, val]) => {
      const label = role.replaceAll("_", "-");
      return `
        <div class="sp-swatch-item">
          <div class="sp-swatch-box" style="background:${val};border-radius:${radius};"></div>
          <div class="sp-swatch-role">${label}</div>
          <code class="sp-swatch-hex">${val}</code>
        </div>
      `;
    })
    .join("");

  const mdLines = (markdownText || "").split("\n");
  const mdPreviewHtml = mdLines
    .slice(0, 14)
    .map((line, idx) => {
      const safe = line.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
      return `<div class="sp-code-line"><span class="sp-ln">${idx + 1}</span><span>${safe || " "}</span></div>`;
    })
    .join("");

  const sectionChips = [
    ["#sp-sec-warna", "Warna"],
    ["#sp-sec-typo", "Tipografi"],
    ["#sp-sec-layout", "Layout & Spacing"],
    ["#sp-sec-bentuk", "Bentuk"],
    ["#sp-sec-elev", "Elevation & Depth"],
    ["#sp-sec-comp", "Komponen"],
    ["#sp-sec-motion", "Motion"],
    ["#sp-sec-rules", "Aturan (Do's & Don'ts)"],
  ]
    .map(([href, label]) => `<a class="sp-chip" href="${href}">${label}</a>`)
    .join("");

  const spacingEntries = Object.entries(design.tokens.spacing || {});
  const spacingHtml = spacingEntries
    .slice(0, 7)
    .map(([k, v]) => {
      const px = Math.min(100, Math.max(8, (parseInt(v, 10) || 8) * 1.5));
      return `<div class="sp-bar-row"><code>${k}</code><div class="sp-bar-track"><div class="sp-bar-fill" style="width:${px}%;"></div></div><span>${v}</span></div>`;
    })
    .join("");

  const radiusEntries = Object.entries(design.tokens.radius || {});
  const shapesHtml = radiusEntries
    .slice(0, 6)
    .map(
      ([k, v]) =>
        `<div class="sp-shape-item"><div class="sp-shape-box" style="border-radius:${v};"></div><code>${k} · ${v}</code></div>`
    )
    .join("");

  const compHtml = (design.components || []).length
    ? design.components
        .slice(0, 18)
        .map((c) => `<span class="sp-chip" title="${c.description}">${c.name}</span>`)
        .join("")
    : `<span class="sp-chip">Button</span><span class="sp-chip">Card</span><span class="sp-chip">Field</span><span class="sp-chip">Chip</span>`;

  const dosHtml = (design.guidelines?.dos || ["Use semantic tokens consistently."])
    .slice(0, 6)
    .map((item) => `<li class="sp-do-item"><span>✓</span><span>${item}</span></li>`)
    .join("");
  const dontsHtml = (design.guidelines?.donts || ["Avoid raw hex literals."])
    .slice(0, 6)
    .map((item) => `<li class="sp-dont-item"><span>✕</span><span>${item}</span></li>`)
    .join("");

  const displayFont = (design.typography.font_display || design.typography.font_sans).split(",")[0];
  const bodyFont = design.typography.font_sans.split(",")[0];
  const monoFont = design.typography.font_mono.split(",")[0];
  const motion = design.motion || {
    easing: "cubic-bezier(0.22, 1, 0.36, 1)",
    fast: "160ms",
    normal: "320ms",
    slow: "640ms",
  };

  return `
    ${renderStressBanner(stressMode)}
    <div class="sp-two-col sp-section">
      <div class="sp-card">
        <span class="sp-pill">DESIGN.md • v${design.version}</span>
        <h2 class="sp-h2" style="margin-top:8px;">${copy.title}</h2>
        <p class="sp-muted">${copy.subtitle}</p>
        <div class="sp-btn-row" style="margin-top:14px;">
          <button class="sp-btn sp-btn-primary" type="button">${copy.cta}</button>
          <button class="sp-btn sp-btn-secondary" type="button">Secondary</button>
        </div>
      </div>
      <div class="sp-code-card">
        <div class="sp-between" style="margin-bottom:8px;">
          <span style="font-size:12px;font-weight:700;">DESIGN.md (${mdLines.length} baris)</span>
        </div>
        <div class="sp-code-lines">${mdPreviewHtml}</div>
      </div>
    </div>

    <div class="sp-card sp-section">
      <h3 class="sp-section-title">Isi File</h3>
      <div class="sp-btn-row">${sectionChips}</div>
    </div>

    <div id="sp-sec-warna" class="sp-card sp-section">
      <h3 class="sp-section-title">Warna (${mode})</h3>
      <div class="sp-swatch-grid">${swatches}</div>
      <div class="sp-inverse-bar" style="background:linear-gradient(90deg, ${colors.surface}, ${colors.primary}, ${colors.on_surface});"></div>
    </div>

    <div id="sp-sec-typo" class="sp-card sp-section">
      <h3 class="sp-section-title">Tipografi</h3>
      <p class="sp-muted" style="margin-bottom:12px;">
        Two families: <strong>${displayFont}</strong> for display &amp; headlines, and <strong>${bodyFont}</strong> for UI &amp; body.
      </p>
      <div class="sp-two-col" style="margin-bottom:12px;">
        <div class="sp-aa-card" style="font-family:'${displayFont}', sans-serif;">
          <div class="sp-aa">Aa</div>
          <strong>${displayFont}</strong>
          <span class="sp-muted">Display, headlines, titles</span>
        </div>
        <div class="sp-aa-card" style="font-family:'${bodyFont}', sans-serif;">
          <div class="sp-aa">Aa</div>
          <strong>${bodyFont}</strong>
          <span class="sp-muted">UI, figures, body • Mono: ${monoFont}</span>
        </div>
      </div>
      <div class="sp-typo-sample">
        <div class="sp-between"><span class="sp-muted">display</span><strong style="font-family:'${displayFont}', sans-serif;font-size:36px;line-height:1.1;">${copy.title}</strong><span>60px</span></div>
        <div class="sp-between"><span class="sp-muted">body-lg</span><span style="font-family:'${bodyFont}', sans-serif;font-size:18px;">Body text sets the pace of reading on every page.</span><span>18px</span></div>
        <div class="sp-between"><span class="sp-muted">label</span><strong style="font-family:'${bodyFont}', sans-serif;font-size:14px;letter-spacing:0.04em;">SECTION LABEL</strong><span>14px</span></div>
      </div>
    </div>

    <div class="sp-three-col sp-section">
      <div id="sp-sec-layout" class="sp-card">
        <h3 class="sp-section-title">Layout &amp; Spacing</h3>
        <div class="sp-stack">${spacingHtml}</div>
      </div>
      <div id="sp-sec-bentuk" class="sp-card">
        <h3 class="sp-section-title">Bentuk (Radius)</h3>
        <div class="sp-shape-grid">${shapesHtml}</div>
      </div>
      <div id="sp-sec-elev" class="sp-card">
        <h3 class="sp-section-title">Elevation &amp; Depth</h3>
        <p class="sp-muted">${design.elevation_notes || "Most surfaces are flat with 1px hairline borders; float shadows are reserved for modals & showpiece cards."}</p>
        <div class="sp-elev-preview" style="box-shadow:${design.tokens.elevation.md || "0 4px 12px rgb(15 23 42 / 0.1)"};border-radius:${radius};">Elevated Surface</div>
      </div>
    </div>

    <div class="sp-two-col sp-section">
      <div id="sp-sec-comp" class="sp-card">
        <h3 class="sp-section-title">Komponen (${(design.components || []).length || 4})</h3>
        <div class="sp-btn-row">${compHtml}</div>
      </div>
      <div id="sp-sec-motion" class="sp-card">
        <h3 class="sp-section-title">Motion</h3>
        <svg viewBox="0 0 120 48" class="sp-motion-svg" aria-hidden="true">
          <path d="M 6 42 C 28 42, 42 6, 114 6" fill="none" stroke="var(--color-primary, #086ad8)" stroke-width="2.5" stroke-linecap="round"/>
        </svg>
        <code class="sp-code-chip">${motion.easing}</code>
        <div class="sp-between" style="margin-top:8px;font-size:12px;"><span>Fast / Hover</span><strong>${motion.fast}</strong></div>
        <div class="sp-between" style="font-size:12px;"><span>Accordion / Pill</span><strong>${motion.normal}</strong></div>
        <div class="sp-between" style="font-size:12px;"><span>Showpiece Entrance</span><strong>${motion.slow}</strong></div>
      </div>
    </div>

    <div id="sp-sec-rules" class="sp-card">
      <h3 class="sp-section-title">Aturan (Do's &amp; Don'ts)</h3>
      <div class="sp-two-col">
        <div>
          <strong style="color:var(--color-success, #15803d);font-size:13px;">Lakukan (Do)</strong>
          <ul class="sp-rule-list">${dosHtml}</ul>
        </div>
        <div>
          <strong style="color:var(--color-error, #dc2626);font-size:13px;">Hindari (Don't)</strong>
          <ul class="sp-rule-list">${dontsHtml}</ul>
        </div>
      </div>
    </div>
  `;
}

function renderSaasDashboard(design, mode, stressMode) {
  const copy = getStressCopy(stressMode, design);
  if (stressMode === "empty") {
    return `
      <div class="sp-dash-layout">
        <aside class="sp-dash-sidebar">
          <div class="sp-dash-brand">${design.name}</div>
          <nav class="sp-dash-nav">
            <a class="sp-nav-item active">Overview</a>
            <a class="sp-nav-item">Compute</a>
            <a class="sp-nav-item">Storage</a>
            <a class="sp-nav-item">Billing</a>
          </nav>
        </aside>
        <div class="sp-dash-main">${renderStressBanner("empty")}</div>
      </div>
    `;
  }

  return `
    ${renderStressBanner(stressMode)}
    <div class="sp-dash-layout">
      <aside class="sp-dash-sidebar">
        <div class="sp-dash-brand">${design.name}</div>
        <nav class="sp-dash-nav">
          <a class="sp-nav-item active">Overview</a>
          <a class="sp-nav-item">Compute</a>
          <a class="sp-nav-item">Storage</a>
          <a class="sp-nav-item">Billing</a>
          <a class="sp-nav-item">Settings</a>
        </nav>
      </aside>
      <div class="sp-dash-main">
        <div class="sp-header-row">
          <div>
            <h2 class="sp-h2">Cluster Overview</h2>
            <p class="sp-muted">${copy.subtitle}</p>
          </div>
          <div class="sp-btn-row">
            <button class="sp-btn sp-btn-secondary" type="button">Export CSV</button>
            <button class="sp-btn sp-btn-primary" type="button">+ New Cluster</button>
          </div>
        </div>

        <div class="sp-kpi-grid">
          <div class="sp-card sp-kpi">
            <span class="sp-muted">Active Instances</span>
            <strong>24</strong>
            <span class="sp-badge sp-badge-success">+12% this week</span>
          </div>
          <div class="sp-card sp-kpi">
            <span class="sp-muted">Monthly Spend</span>
            <strong>$1,420</strong>
            <span class="sp-badge sp-badge-info">Within budget</span>
          </div>
          <div class="sp-card sp-kpi">
            <span class="sp-muted">API P95 Latency</span>
            <strong>38 ms</strong>
            <span class="sp-badge sp-badge-success">Healthy</span>
          </div>
          <div class="sp-card sp-kpi">
            <span class="sp-muted">Uptime (30d)</span>
            <strong>99.98%</strong>
            <span class="sp-badge sp-badge-warning">1 notice</span>
          </div>
        </div>

        <div class="sp-card sp-table-wrap">
          <table class="sp-table">
            <thead>
              <tr><th>Cluster</th><th>Region</th><th>Status</th><th>CPU</th></tr>
            </thead>
            <tbody>
              <tr>
                <td><code>${copy.tableName}</code></td>
                <td>ap-southeast-3</td>
                <td><span class="sp-badge sp-badge-success">Healthy</span></td>
                <td>42%</td>
              </tr>
              <tr>
                <td><code>staging-sby-worker-02</code></td>
                <td>ap-southeast-3</td>
                <td><span class="sp-badge sp-badge-warning">Scaling</span></td>
                <td>78%</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `;
}

function renderAuthForm(design, mode, stressMode) {
  const copy = getStressCopy(stressMode, design);
  if (stressMode === "empty") {
    return renderStressBanner("empty");
  }
  const hasErr = stressMode === "error";

  return `
    <div class="sp-auth-wrap">
      <div class="sp-card sp-auth-card">
        <span class="sp-pill">${design.name}</span>
        <h2 class="sp-h2" style="margin-top:8px;">Sign in to your workspace</h2>
        <p class="sp-muted" style="margin-bottom:16px;">${copy.subtitle}</p>
        ${hasErr ? renderStressBanner("error") : ""}
        <div class="sp-stack">
          <label class="sp-field">
            <span>Work Email</span>
            <input class="sp-input ${hasErr ? "sp-input-error" : ""}" type="email" value="${copy.email}" readonly>
            ${hasErr ? `<span class="sp-error-text">Email domain is not authorized for SSO.</span>` : ""}
          </label>
          <label class="sp-field">
            <span>Password</span>
            <input class="sp-input ${hasErr ? "sp-input-error" : ""}" type="password" value="••••••••••••" readonly>
          </label>
          <div class="sp-between">
            <label class="sp-check"><input type="checkbox" checked> Remember device</label>
            <a class="sp-link" href="#forgot">Forgot password?</a>
          </div>
          <button class="sp-btn sp-btn-primary sp-btn-block" type="button">${copy.cta}</button>
          <button class="sp-btn sp-btn-secondary sp-btn-block" type="button">Continue with Google SSO</button>
        </div>
      </div>
    </div>
  `;
}

function renderLandingPage(design, mode, stressMode) {
  const copy = getStressCopy(stressMode, design);
  if (stressMode === "empty") {
    return renderStressBanner("empty");
  }

  return `
    ${renderStressBanner(stressMode)}
    <nav class="sp-landing-nav">
      <strong>${design.name}</strong>
      <div class="sp-btn-row">
        <a class="sp-link" href="#features">Features</a>
        <a class="sp-link" href="#pricing">Pricing</a>
        <button class="sp-btn sp-btn-primary" type="button">${copy.cta}</button>
      </div>
    </nav>

    <section class="sp-hero">
      <span class="sp-pill">Open Source • Local-First</span>
      <h1 class="sp-hero-title">${copy.title}</h1>
      <p class="sp-muted sp-hero-sub">${copy.subtitle}</p>
      <div class="sp-btn-row" style="justify-content:center;">
        <button class="sp-btn sp-btn-primary" type="button">${copy.cta}</button>
        <button class="sp-btn sp-btn-secondary" type="button">Read Documentation</button>
      </div>
    </section>

    <section class="sp-three-col">
      <div class="sp-card">
        <h3>Deterministic OKLCH</h3>
        <p class="sp-muted">Generate perceptually uniform Light &amp; Dark palettes from a single primary color.</p>
      </div>
      <div class="sp-card">
        <h3>Live WCAG Audit</h3>
        <p class="sp-muted">Catch low-contrast pairs early and fix lightness in one click before coding.</p>
      </div>
      <div class="sp-card">
        <h3>Multi-Stack Export</h3>
        <p class="sp-muted">Emit clean DESIGN.md, CSS variables, Tailwind, and Dasa UI oklch tokens.</p>
      </div>
    </section>
  `;
}

function renderEcommerce(design, mode, stressMode) {
  const copy = getStressCopy(stressMode, design);
  if (stressMode === "empty") {
    return renderStressBanner("empty");
  }

  return `
    ${renderStressBanner(stressMode)}
    <div class="sp-header-row">
      <div>
        <span class="sp-pill">Storefront Specimen</span>
        <h2 class="sp-h2">${design.name} Store</h2>
      </div>
      <button class="sp-btn sp-btn-secondary" type="button">Cart (2)</button>
    </div>

    <div class="sp-two-col">
      <div class="sp-card sp-product-card">
        <div class="sp-product-media">
          <span class="sp-badge sp-badge-success">In Stock</span>
        </div>
        <div class="sp-stack" style="margin-top:12px;">
          <div class="sp-between">
            <span class="sp-muted">Hardware • Studio Gear</span>
            <strong>★ 4.9 (128)</strong>
          </div>
          <h3 style="margin:0;font-size:18px;">${copy.productTitle}</h3>
          <p class="sp-muted">${copy.subtitle}</p>
          <div class="sp-between">
            <strong style="font-size:20px;">$189.00</strong>
            <div class="sp-btn-row">
              <span class="sp-chip active">Slate</span>
              <span class="sp-chip">Cobalt</span>
            </div>
          </div>
          <button class="sp-btn sp-btn-primary sp-btn-block" type="button">Add to Cart — $189.00</button>
        </div>
      </div>

      <div class="sp-card">
        <h3 class="sp-section-title">Order Summary</h3>
        <div class="sp-stack">
          <div class="sp-between"><span>Subtotal (2 items)</span><strong>$248.00</strong></div>
          <div class="sp-between"><span>Shipping</span><span class="sp-badge sp-badge-success">Free</span></div>
          <hr style="border:none;border-top:1px solid var(--color-border);width:100%;">
          <div class="sp-between"><strong>Total</strong><strong>$248.00</strong></div>
          ${stressMode === "error" ? `<span class="sp-error-text">Promo code EXPIRED2026 is no longer valid.</span>` : ""}
          <button class="sp-btn sp-btn-primary sp-btn-block" type="button">Proceed to Checkout</button>
        </div>
      </div>
    </div>
  `;
}

window.renderSpecimenCase = function renderSpecimenCase(
  design,
  mode,
  activeCase,
  stressMode,
  markdownText = ""
) {
  switch (activeCase) {
    case "saas-dashboard":
      return renderSaasDashboard(design, mode, stressMode);
    case "auth-form":
      return renderAuthForm(design, mode, stressMode);
    case "landing-page":
      return renderLandingPage(design, mode, stressMode);
    case "e-commerce":
      return renderEcommerce(design, mode, stressMode);
    case "token-sheet":
    default:
      return renderTokenSheet(design, mode, stressMode, markdownText);
  }
};
