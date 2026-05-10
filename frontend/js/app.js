/**
 * Rice Disease AI — Frontend Application
 *
 * Handles image upload (file + drag-and-drop + URL), calls the /api/detect
 * endpoint, and renders the diagnostic report with treatment recommendations.
 */

'use strict';

// ── DOM refs ──────────────────────────────────────────────────────────────
const dropZone        = document.getElementById('drop-zone');
const dropZoneContent = document.getElementById('drop-zone-content');
const previewImg      = document.getElementById('preview-img');
const fileInput       = document.getElementById('file-input');
const urlInput        = document.getElementById('url-input');
const clearBtn        = document.getElementById('clear-btn');
const detectBtn       = document.getElementById('detect-btn');
const detectBtnText   = document.getElementById('detect-btn-text');
const detectSpinner   = document.getElementById('detect-spinner');
const apiKeyNotice    = document.getElementById('api-key-notice');
const resultsSection  = document.getElementById('results-section');
const statusBanner    = document.getElementById('status-banner');
const detectionsContainer = document.getElementById('detections-container');
const noDetectionMsg  = document.getElementById('no-detection-msg');

// ── State ─────────────────────────────────────────────────────────────────
let selectedFile = null;
let isLoading    = false;

// ── Init ──────────────────────────────────────────────────────────────────
(async function init() {
  try {
    const res  = await fetch('/api/health');
    const data = await res.json();
    if (!data.api_key_configured) {
      apiKeyNotice.classList.remove('hidden');
    }
  } catch (_) {
    // Health check failure is non-fatal
  }
})();

// ── Drop zone — click to open file picker ─────────────────────────────────
dropZone.addEventListener('click', () => {
  if (!isLoading) fileInput.click();
});
dropZone.addEventListener('keydown', (e) => {
  if (e.key === 'Enter' || e.key === ' ') {
    e.preventDefault();
    if (!isLoading) fileInput.click();
  }
});

// ── Drop zone — drag & drop ───────────────────────────────────────────────
dropZone.addEventListener('dragover', (e) => {
  e.preventDefault();
  dropZone.classList.add('drag-over');
});
dropZone.addEventListener('dragleave', () => {
  dropZone.classList.remove('drag-over');
});
dropZone.addEventListener('drop', (e) => {
  e.preventDefault();
  dropZone.classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (file) handleFileSelect(file);
});

// ── File input change ─────────────────────────────────────────────────────
fileInput.addEventListener('change', () => {
  if (fileInput.files[0]) handleFileSelect(fileInput.files[0]);
});

// ── URL input ─────────────────────────────────────────────────────────────
urlInput.addEventListener('input', () => {
  const hasUrl = urlInput.value.trim().length > 0;
  if (hasUrl) {
    // Clear file selection when URL is typed
    selectedFile = null;
    showDropZoneContent();
  }
  updateButtons();
});

// ── Clear button ──────────────────────────────────────────────────────────
clearBtn.addEventListener('click', resetState);

// ── Detect button ─────────────────────────────────────────────────────────
detectBtn.addEventListener('click', runDetection);

// ── Helpers ───────────────────────────────────────────────────────────────

function handleFileSelect(file) {
  const allowed = ['image/png', 'image/jpeg', 'image/webp', 'image/bmp'];
  if (!allowed.includes(file.type)) {
    showError('Unsupported file type. Please upload PNG, JPG, JPEG, WEBP, or BMP.');
    return;
  }
  if (file.size > 16 * 1024 * 1024) {
    showError('File is too large. Maximum size is 16 MB.');
    return;
  }

  selectedFile = file;
  urlInput.value = '';

  const reader = new FileReader();
  reader.onload = (e) => {
    previewImg.src = e.target.result;
    previewImg.classList.remove('hidden');
    dropZoneContent.classList.add('hidden');
  };
  reader.readAsDataURL(file);

  updateButtons();
}

function showDropZoneContent() {
  previewImg.src = '';
  previewImg.classList.add('hidden');
  dropZoneContent.classList.remove('hidden');
}

function updateButtons() {
  const hasInput = selectedFile !== null || urlInput.value.trim().length > 0;
  detectBtn.disabled = !hasInput || isLoading;
  clearBtn.disabled  = !hasInput || isLoading;
}

function setLoading(loading) {
  isLoading = loading;
  detectBtnText.textContent = loading ? 'Analysing…' : 'Analyse Image';
  detectSpinner.classList.toggle('hidden', !loading);
  detectBtn.disabled = loading;
  clearBtn.disabled  = loading;
  dropZone.style.pointerEvents = loading ? 'none' : '';
}

function resetState() {
  selectedFile = null;
  fileInput.value = '';
  urlInput.value  = '';
  showDropZoneContent();
  resultsSection.classList.add('hidden');
  statusBanner.innerHTML = '';
  detectionsContainer.innerHTML = '';
  noDetectionMsg.classList.add('hidden');
  updateButtons();
}

// ── Detection ─────────────────────────────────────────────────────────────

async function runDetection() {
  if (isLoading) return;

  setLoading(true);
  resultsSection.classList.add('hidden');
  statusBanner.innerHTML = '';
  detectionsContainer.innerHTML = '';
  noDetectionMsg.classList.add('hidden');

  try {
    let response;

    if (selectedFile) {
      const formData = new FormData();
      formData.append('image', selectedFile);
      response = await fetch('/api/detect', { method: 'POST', body: formData });
    } else {
      const imageUrl = urlInput.value.trim();
      response = await fetch('/api/detect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ image_url: imageUrl }),
      });
    }

    const data = await response.json();

    if (!response.ok || data.status === 'error') {
      showError(data.message || `Server error (HTTP ${response.status})`);
      return;
    }

    renderReport(data);

  } catch (err) {
    showError(`Network error: ${err.message}. Please check your connection and try again.`);
  } finally {
    setLoading(false);
  }
}

// ── Rendering ─────────────────────────────────────────────────────────────

function renderReport(data) {
  resultsSection.classList.remove('hidden');
  resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });

  // Status banner
  renderStatusBanner(data);

  if (data.status === 'no_detection' || !data.detections || data.detections.length === 0) {
    noDetectionMsg.classList.remove('hidden');
    return;
  }

  // Detection cards
  data.detections.forEach((det, idx) => {
    const card = buildDetectionCard(det, idx);
    detectionsContainer.appendChild(card);
  });
}

function renderStatusBanner(data) {
  let cls, icon, title;

  if (data.status === 'healthy') {
    cls   = 'status-banner--healthy';
    icon  = '✅';
    title = 'Healthy Plant';
  } else if (data.status === 'disease_detected') {
    cls   = 'status-banner--disease';
    icon  = '⚠️';
    title = 'Disease Detected';
  } else {
    cls   = 'status-banner--none';
    icon  = '🔍';
    title = 'No Detection';
  }

  statusBanner.className = `status-banner ${cls}`;
  statusBanner.innerHTML = `
    <span class="status-banner__icon">${icon}</span>
    <div class="status-banner__text">
      <div>${title}</div>
      <div class="status-banner__summary">${escHtml(data.summary || '')}</div>
    </div>
  `;
}

function buildDetectionCard(det, idx) {
  const card = document.createElement('div');
  card.className = 'detection-card';

  const severityClass = `severity-pill--${det.severity || 'mild'}`;
  const severityLabel = capitalise(det.severity || 'mild');
  const info = det.disease_info || {};

  // ── Header ──────────────────────────────────────────────────────────────
  card.innerHTML = `
    <div class="detection-card__header">
      <div class="detection-card__name">${escHtml(det.display_name || det.class_name)}</div>
      <div class="detection-card__meta">
        <span class="confidence-pill">🎯 ${det.confidence_pct}% confidence</span>
        <span class="severity-pill ${severityClass}">${severityLabel}</span>
      </div>
    </div>
    <div class="detection-card__body">
      ${buildDiseaseInfo(info)}
      ${det.immediate_action ? buildImmediateAction(det.immediate_action) : ''}
      ${buildTreatmentTabs(det.treatments || {}, idx)}
    </div>
  `;

  // Activate tab logic after insertion
  setTimeout(() => activateTabs(card, idx), 0);

  return card;
}

function buildDiseaseInfo(info) {
  if (!info || !info.description) return '';

  const metaTags = [
    info.pathogen   ? `<span class="meta-tag"><strong>Pathogen:</strong> ${escHtml(info.pathogen)}</span>` : '',
    info.scientific_name ? `<span class="meta-tag"><strong>Pathogen name:</strong> <em>${escHtml(info.scientific_name)}</em></span>` : '',
    info.economic_impact ? `<span class="meta-tag"><strong>Impact:</strong> ${escHtml(info.economic_impact)}</span>` : '',
  ].filter(Boolean).join('');

  const symptoms = (info.symptoms || []).map(s => `<li>${escHtml(s)}</li>`).join('');

  return `
    <div class="disease-info">
      <p class="disease-info__desc">${escHtml(info.description)}</p>
      ${metaTags ? `<div class="disease-info__meta">${metaTags}</div>` : ''}
      ${symptoms ? `
        <p style="font-size:0.875rem;font-weight:600;margin-bottom:0.5rem;color:var(--clr-text)">Key Symptoms</p>
        <ul class="symptoms-list">${symptoms}</ul>
      ` : ''}
    </div>
  `;
}

function buildImmediateAction(action) {
  return `
    <div class="immediate-action">
      <div class="immediate-action__label">⚡ Immediate Action Required</div>
      <div class="immediate-action__text">${escHtml(action)}</div>
    </div>
  `;
}

function buildTreatmentTabs(treatments, idx) {
  const tabs = [
    { key: 'chemical',   label: '💊 Chemical',   type: 'chemical' },
    { key: 'biological', label: '🌿 Biological',  type: 'bio' },
    { key: 'cultural',   label: '🌾 Cultural',    type: 'cultural' },
    { key: 'prevention', label: '🛡️ Prevention',  type: 'prev' },
  ];

  const navItems = tabs.map((t, i) => `
    <button
      class="tab-btn${i === 0 ? ' active' : ''}"
      data-tab="${t.key}-${idx}"
      data-card="${idx}"
    >${t.label}</button>
  `).join('');

  const panels = tabs.map((t, i) => {
    const items = treatments[t.key] || [];
    return `
      <div
        class="tab-panel${i === 0 ? ' active' : ''}"
        id="tab-${t.key}-${idx}"
      >
        ${items.length === 0
          ? `<p class="empty-state">No ${t.label.replace(/[^\w\s]/g, '').trim()} recommendations available.</p>`
          : buildTreatmentList(items, t.type)
        }
      </div>
    `;
  }).join('');

  return `
    <div class="treatment-tabs">
      <div class="treatment-tabs__nav">${navItems}</div>
      ${panels}
    </div>
  `;
}

function buildTreatmentList(items, type) {
  const listItems = items.map(item => {
    if (typeof item === 'string') {
      return `
        <li class="treatment-item treatment-item--${type}">
          <div class="treatment-item__detail">${escHtml(item)}</div>
        </li>
      `;
    }
    // Chemical object with name, rate, frequency, notes
    return `
      <li class="treatment-item treatment-item--${type}">
        <div class="treatment-item__name">${escHtml(item.name || '')}</div>
        <div class="treatment-item__detail">
          ${item.rate      ? `<span><strong>Rate:</strong> ${escHtml(item.rate)}</span>` : ''}
          ${item.frequency ? `<span><strong>Frequency:</strong> ${escHtml(item.frequency)}</span>` : ''}
          ${item.notes     ? `<span><strong>Notes:</strong> ${escHtml(item.notes)}</span>` : ''}
        </div>
      </li>
    `;
  }).join('');

  return `<ul class="treatment-list">${listItems}</ul>`;
}

function activateTabs(card, idx) {
  const tabBtns = card.querySelectorAll('.tab-btn');
  tabBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      const tabKey = btn.dataset.tab;
      const cardIdx = btn.dataset.card;

      // Deactivate all tabs in this card
      card.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      card.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));

      // Activate clicked tab
      btn.classList.add('active');
      const panel = card.querySelector(`#tab-${tabKey}`);
      if (panel) panel.classList.add('active');
    });
  });
}

// ── Error display ─────────────────────────────────────────────────────────

function showError(message) {
  resultsSection.classList.remove('hidden');
  statusBanner.className = 'status-banner status-banner--disease';
  statusBanner.innerHTML = `
    <span class="status-banner__icon">❌</span>
    <div class="status-banner__text">
      <div>Error</div>
      <div class="status-banner__summary">${escHtml(message)}</div>
    </div>
  `;
  detectionsContainer.innerHTML = '';
  noDetectionMsg.classList.add('hidden');
  resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
}

// ── Utilities ─────────────────────────────────────────────────────────────

function escHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function capitalise(str) {
  return str.charAt(0).toUpperCase() + str.slice(1);
}
