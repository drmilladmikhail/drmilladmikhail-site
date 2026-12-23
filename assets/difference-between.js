(() => {
  const root = document.getElementById("db-app");
  if (!root) return;

  const searchInput = document.getElementById("db-search");
  const countEl = document.getElementById("db-count");
  const emptyEl = document.getElementById("db-empty");
  const toastEl = document.getElementById("db-toast");
  const cards = Array.from(root.querySelectorAll(".db-card"));
  const catBtns = Array.from(root.querySelectorAll(".db-cat-btn"));
  let activeCat = "all";
  let toastTimer = null;

  function normAr(s) {
    return (s || "")
      .toLowerCase()
      .replace(/[\u064B-\u065F\u0670]/g, "")
      .replace(/[أإآ]/g, "ا")
      .replace(/ة/g, "ه")
      .replace(/ى/g, "ي")
      .trim();
  }

  function showToast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove("show"), 3000);
  }

  function applyFilter() {
    const q = normAr(searchInput ? searchInput.value : "");
    let visible = 0;
    cards.forEach(card => {
      const catOk = activeCat === "all" || card.dataset.cat === activeCat;
      const hay = normAr(card.textContent);
      const qOk = !q || hay.includes(q);
      const show = catOk && qOk;
      card.hidden = !show;
      if (show) visible++;
    });
    if (countEl) countEl.textContent = `${visible} مقارنة من ${cards.length}`;
    if (emptyEl) emptyEl.hidden = visible > 0;
  }

  catBtns.forEach(btn => {
    btn.addEventListener("click", () => {
      activeCat = btn.dataset.cat;
      catBtns.forEach(b => b.classList.toggle("active", b === btn));
      applyFilter();
    });
  });

  if (searchInput) searchInput.addEventListener("input", applyFilter);

  /* ===================== HD 1080x1350 COMPARISON CARD GENERATOR ===================== */
  function roundRectPath(c, x, y, w, h, r) {
    const rad = Math.min(r, w / 2, h / 2);
    c.beginPath();
    c.moveTo(x + rad, y);
    c.arcTo(x + w, y, x + w, y + h, rad);
    c.arcTo(x + w, y + h, x, y + h, rad);
    c.arcTo(x, y + h, x, y, rad);
    c.arcTo(x, y, x + w, y, rad);
    c.closePath();
  }

  function wrapLines(c, text, maxWidth) {
    const words = (text || "").trim().split(/\s+/);
    const lines = [];
    let line = "";
    for (let i = 0; i < words.length; i++) {
      const test = line ? line + " " + words[i] : words[i];
      if (c.measureText(test).width > maxWidth && line) {
        lines.push(line);
        line = words[i];
      } else {
        line = test;
      }
    }
    if (line) lines.push(line);
    return lines;
  }

  function drawBrandMark(c, cx, cy, size) {
    const half = size / 2;
    c.save();
    roundRectPath(c, cx - half, cy - half, size, size, size * 0.28);
    c.fillStyle = "#122139";
    c.fill();
    c.lineWidth = 3;
    c.strokeStyle = "#e5b963";
    c.stroke();

    c.beginPath();
    c.moveTo(cx - size * 0.27, cy - size * 0.06);
    c.quadraticCurveTo(cx, cy - size * 0.34, cx + size * 0.27, cy - size * 0.06);
    c.strokeStyle = "#e5b963";
    c.lineWidth = Math.max(4, size * 0.07);
    c.lineCap = "round";
    c.stroke();

    c.direction = "rtl";
    c.fillStyle = "#f7f3ea";
    c.font = `700 ${Math.round(size * 0.44)}px "Noto Naskh Arabic", "IBM Plex Sans Arabic", Tahoma, sans-serif`;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.fillText("م", cx, cy + size * 0.16);
    c.restore();
  }

  function downloadComparisonCard(card) {
    const W = 1080;
    const H = 1350;
    const canvas = document.createElement("canvas");
    canvas.width = W;
    canvas.height = H;
    const ctx = canvas.getContext("2d");
    const FONT = '"IBM Plex Sans Arabic", "Segoe UI", Tahoma, sans-serif';

    const title = card.querySelector("h2")?.textContent?.trim() || "";
    const colA = card.querySelector("th.col-a")?.textContent?.trim() || "";
    const colB = card.querySelector("th.col-b")?.textContent?.trim() || "";
    const rows = Array.from(card.querySelectorAll("tbody tr")).slice(0, 4).map(tr => {
      const tds = tr.querySelectorAll("td");
      return {
        aspect: tds[0]?.textContent?.trim() || "",
        a: tds[1]?.textContent?.trim() || "",
        b: tds[2]?.textContent?.trim() || ""
      };
    });
    const takeaway = card.querySelector(".db-takeaway")?.textContent?.trim() || "";

    // Background
    const bg = ctx.createLinearGradient(0, 0, W * 0.4, H);
    bg.addColorStop(0, "#0b1322");
    bg.addColorStop(0.55, "#111f36");
    bg.addColorStop(1, "#0c2529");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    const g1 = ctx.createRadialGradient(W * 0.16, H * 0.12, 20, W * 0.16, H * 0.12, 700);
    g1.addColorStop(0, "rgba(33, 128, 114, 0.34)");
    g1.addColorStop(1, "transparent");
    ctx.fillStyle = g1;
    ctx.fillRect(0, 0, W, H);

    // Inner frame
    const pad = 48;
    roundRectPath(ctx, pad, pad, W - pad * 2, H - pad * 2, 40);
    ctx.strokeStyle = "rgba(255, 255, 255, 0.14)";
    ctx.lineWidth = 2.5;
    ctx.stroke();

    // Eyebrow & Title
    ctx.save();
    ctx.direction = "rtl";
    ctx.textAlign = "center";
    ctx.fillStyle = "#e5b963";
    ctx.font = `700 28px ${FONT}`;
    ctx.fillText("دليل الفرق بين… — مقارنة نفسية سريعة", W / 2, 122);

    ctx.fillStyle = "#fbf8f1";
    ctx.font = `800 44px ${FONT}`;
    const titleLines = wrapLines(ctx, title, W - 180);
    titleLines.forEach((ln, i) => ctx.fillText(ln, W / 2, 188 + i * 56));
    ctx.restore();

    // Two column headers
    const boxX = 82;
    const boxW = W - boxX * 2;
    const colGap = 24;
    const colW = (boxW - colGap) / 2;
    const rightColX = boxX + colW + colGap; // Column A (RTL first)
    const leftColX = boxX;                  // Column B (RTL second)
    let curY = 188 + titleLines.length * 56 + 26;

    // Header pill A (mint)
    roundRectPath(ctx, rightColX, curY, colW, 68, 18);
    ctx.fillStyle = "rgba(116, 224, 192, 0.16)";
    ctx.fill();
    ctx.strokeStyle = "rgba(116, 224, 192, 0.45)";
    ctx.lineWidth = 2;
    ctx.stroke();

    // Header pill B (coral)
    roundRectPath(ctx, leftColX, curY, colW, 68, 18);
    ctx.fillStyle = "rgba(240, 138, 123, 0.16)";
    ctx.fill();
    ctx.strokeStyle = "rgba(240, 138, 123, 0.45)";
    ctx.stroke();

    ctx.save();
    ctx.direction = "rtl";
    ctx.textAlign = "center";
    ctx.font = `800 29px ${FONT}`;
    ctx.fillStyle = "#9bf0d7";
    ctx.fillText(colA, rightColX + colW / 2, curY + 44);
    ctx.fillStyle = "#f8b3a8";
    ctx.fillText(colB, leftColX + colW / 2, curY + 44);
    ctx.restore();

    curY += 86;

    // Comparison rows
    const rowH = 166;
    rows.forEach((r) => {
      roundRectPath(ctx, boxX, curY, boxW, rowH, 22);
      ctx.fillStyle = "rgba(255, 255, 255, 0.05)";
      ctx.fill();
      ctx.strokeStyle = "rgba(255, 255, 255, 0.1)";
      ctx.lineWidth = 1.5;
      ctx.stroke();

      // Aspect header
      ctx.save();
      ctx.direction = "rtl";
      ctx.textAlign = "center";
      ctx.fillStyle = "#e5b963";
      ctx.font = `700 23px ${FONT}`;
      ctx.fillText(r.aspect, W / 2, curY + 34);

      // Divider line
      ctx.beginPath();
      ctx.moveTo(W / 2, curY + 50);
      ctx.lineTo(W / 2, curY + rowH - 18);
      ctx.strokeStyle = "rgba(255, 255, 255, 0.12)";
      ctx.stroke();

      // Column A text (right half)
      ctx.textAlign = "right";
      ctx.fillStyle = "#eef4f9";
      ctx.font = `500 23px ${FONT}`;
      const linesA = wrapLines(ctx, r.a, colW - 36).slice(0, 3);
      linesA.forEach((ln, idx) => ctx.fillText(ln, rightColX + colW - 22, curY + 78 + idx * 33));

      // Column B text (left half)
      const linesB = wrapLines(ctx, r.b, colW - 36).slice(0, 3);
      linesB.forEach((ln, idx) => ctx.fillText(ln, leftColX + colW - 22, curY + 78 + idx * 33));
      ctx.restore();

      curY += rowH + 14;
    });

    // Takeaway strip
    if (takeaway && curY + 110 < H - 150) {
      roundRectPath(ctx, boxX, curY + 4, boxW, 108, 20);
      ctx.fillStyle = "rgba(116, 224, 192, 0.1)";
      ctx.fill();
      ctx.strokeStyle = "rgba(116, 224, 192, 0.3)";
      ctx.stroke();

      ctx.save();
      ctx.direction = "rtl";
      ctx.textAlign = "center";
      ctx.fillStyle = "#e6f6f1";
      ctx.font = `600 24px ${FONT}`;
      const tLines = wrapLines(ctx, takeaway, boxW - 56).slice(0, 2);
      tLines.forEach((ln, idx) => ctx.fillText(ln, W / 2, curY + 48 + idx * 36));
      ctx.restore();
    }

    // Footer branding
    const footY = H - 108;
    const logoSize = 58;
    const logoX = W - pad - 68;
    drawBrandMark(ctx, logoX, footY, logoSize);

    ctx.save();
    ctx.direction = "rtl";
    ctx.textAlign = "right";
    ctx.fillStyle = "#f7f3ea";
    ctx.font = `700 28px ${FONT}`;
    ctx.fillText("د. ميلاد ميخائيل", logoX - logoSize / 2 - 20, footY - 4);
    ctx.fillStyle = "#c2d0e2";
    ctx.font = `500 20px ${FONT}`;
    ctx.fillText("استشاري العلاج النفسي والأسري", logoX - logoSize / 2 - 20, footY + 25);

    ctx.direction = "ltr";
    ctx.textAlign = "left";
    ctx.fillStyle = "#e5b963";
    ctx.font = `700 23px ${FONT}`;
    ctx.fillText("drmilladmikhail.com", pad + 42, footY + 8);
    ctx.restore();

    const slug = card.id || "comparison";
    const link = document.createElement("a");
    link.download = `farq-${slug}.png`;
    link.href = canvas.toDataURL("image/png");
    link.click();
    showToast("تم تحميل بطاقة المقارنة بجودة عالية (PNG)!");
  }

  root.addEventListener("click", async (e) => {
    const dlBtn = e.target.closest(".db-btn-card");
    if (dlBtn) {
      const card = dlBtn.closest(".db-card");
      if (card) {
        if (document.fonts && document.fonts.ready) {
          await document.fonts.ready;
        }
        downloadComparisonCard(card);
      }
      return;
    }

    const cpBtn = e.target.closest(".db-btn-copy");
    if (cpBtn) {
      const card = cpBtn.closest(".db-card");
      if (!card) return;
      const title = card.querySelector("h2")?.textContent?.trim() || "";
      const url = `https://drmilladmikhail.com/difference-between/#${card.id}`;
      const text = `${title}\nاقرأ المقارنة الكاملة هنا:\n${url}`;
      try {
        await navigator.clipboard.writeText(text);
        showToast("تم نسخ رابط المقارنة للمشاركة!");
      } catch {
        const ta = document.createElement("textarea");
        ta.value = text;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
        showToast("تم نسخ رابط المقارنة!");
      }
    }
  });

  applyFilter();
})();
