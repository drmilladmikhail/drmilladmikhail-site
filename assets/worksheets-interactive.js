(() => {
  const root = document.getElementById("wsi-app");
  if (!root) return;

  const STORAGE_KEY = "dm_worksheets_interactive_v1";
  const DAYS = ["السبت", "الأحد", "الإثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة"];
  const paper = document.getElementById("wsi-paper");
  const saveStatus = document.getElementById("wsi-save-status");
  let activeWs = "cbt";

  const tbody = document.getElementById("wsi-mood-tbody");
  if (tbody) {
    DAYS.forEach((day, idx) => {
      const tr = document.createElement("tr");
      tr.innerHTML = `
        <td>${day}</td>
        <td><input data-wsi-field="mood-pct-${idx}" type="text" inputmode="numeric" placeholder="مثال: 65%" style="text-align:center; direction:ltr;"></td>
        <td><input data-wsi-field="mood-feel-${idx}" type="text" placeholder="هادئ / مضغوط..."></td>
        <td><input data-wsi-field="mood-drain-${idx}" type="text" placeholder="سهر / ضغط..."></td>
        <td><input data-wsi-field="mood-charge-${idx}" type="text" placeholder="مشي / قعدة هادية..."></td>
      `;
      tbody.appendChild(tr);
    });
  }

  function syncRanges() {
    const b1 = document.getElementById("wsi-cbt-before");
    const b2 = document.getElementById("wsi-cbt-after");
    const v1 = document.getElementById("wsi-cbt-before-val");
    const v2 = document.getElementById("wsi-cbt-after-val");
    if (b1 && v1) v1.textContent = b1.value + "%";
    if (b2 && v2) v2.textContent = b2.value + "%";
  }

  function loadSaved() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const data = JSON.parse(raw);
        root.querySelectorAll("[data-wsi-field]").forEach(el => {
          if (data[el.dataset.wsiField] !== undefined) el.value = data[el.dataset.wsiField];
        });
      }
    } catch {}
    syncRanges();
  }

  function persistAll() {
    const data = {};
    root.querySelectorAll("[data-wsi-field]").forEach(el => {
      data[el.dataset.wsiField] = el.value;
    });
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
      if (saveStatus) saveStatus.textContent = "✓ تم الحفظ تلقائيًا على جهازك فقط";
    } catch {
      if (saveStatus) saveStatus.textContent = "🔒 يعمل محليًا على جهازك فقط";
    }
  }

  function activateTab(ws) {
    if (!document.getElementById("wsi-panel-" + ws)) return;
    activeWs = ws;
    root.querySelectorAll(".wsi-tab").forEach(t => t.classList.toggle("active", t.dataset.wsiTab === ws));
    root.querySelectorAll(".wsi-panel").forEach(p => p.classList.toggle("active", p.id === "wsi-panel-" + ws));
  }

  root.querySelectorAll(".wsi-tab").forEach(tab => {
    tab.addEventListener("click", () => {
      activateTab(tab.dataset.wsiTab);
      if (history.replaceState) history.replaceState(null, "", "#" + tab.dataset.wsiTab);
    });
  });

  if (location.hash) {
    const h = location.hash.replace("#", "");
    if (["cbt", "boundaries", "panic", "mood"].includes(h)) activateTab(h);
  }

  paper.addEventListener("input", (e) => {
    if (e.target.matches("[data-wsi-field]")) {
      syncRanges();
      persistAll();
    }
  });

  root.querySelectorAll(".wsi-chip").forEach(chip => {
    chip.addEventListener("click", () => {
      const target = document.getElementById(chip.dataset.wsiInsert);
      if (!target) return;
      const txt = chip.dataset.wsiText;
      target.value = target.value.trim() ? target.value.trim() + "\n" + txt : txt;
      persistAll();
      target.focus();
    });
  });

  document.getElementById("wsi-print-filled").addEventListener("click", () => {
    paper.classList.remove("blank-mode");
    window.print();
  });

  document.getElementById("wsi-print-blank").addEventListener("click", () => {
    paper.classList.add("blank-mode");
    window.print();
    setTimeout(() => paper.classList.remove("blank-mode"), 500);
  });

  window.addEventListener("afterprint", () => paper.classList.remove("blank-mode"));

  document.getElementById("wsi-clear").addEventListener("click", () => {
    const panel = document.getElementById("wsi-panel-" + activeWs);
    if (!panel) return;
    panel.querySelectorAll("[data-wsi-field]").forEach(el => {
      el.value = el.type === "range" ? (el.id === "wsi-cbt-before" ? "80" : "35") : "";
    });
    syncRanges();
    persistAll();
    if (saveStatus) saveStatus.textContent = "تم تفريغ الورقة الحالية";
  });

  loadSaved();
})();
