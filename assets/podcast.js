/* Podcast page helpers: RSS copy button and Arabic-aware transcript search (no inline JS). */
(function () {
  function normAr(s) {
    return String(s || "")
      .toLowerCase()
      .replace(/[\u064B-\u065F\u0670\u0640]/g, "")
      .replace(/[أإآ]/g, "ا")
      .replace(/ة/g, "ه")
      .replace(/ى/g, "ي")
      .trim();
  }

  // Copy RSS link with graceful fallback
  document.addEventListener("click", function (e) {
    var btn = e.target.closest && e.target.closest("[data-copy-rss]");
    if (!btn) return;
    var url = btn.getAttribute("data-copy-rss");
    if (!url) return;
    var label = btn.querySelector("[data-copy-label]") || btn;
    var orig = btn.getAttribute("data-orig-label") || label.textContent;
    btn.setAttribute("data-orig-label", orig);

    function done() {
      label.textContent = "تم نسخ رابط RSS ✓";
      clearTimeout(btn._t);
      btn._t = setTimeout(function () { label.textContent = orig; }, 2400);
    }

    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(done, function () {
        fallbackCopy(url, done);
      });
    } else {
      fallbackCopy(url, done);
    }
  });

  function fallbackCopy(text, cb) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); cb(); } catch (err) {}
    document.body.removeChild(ta);
  }

  // Live filter inside each episode's transcript <details>
  Array.prototype.forEach.call(document.querySelectorAll(".pod-transcript"), function (box) {
    var input = box.querySelector(".pod-tr-search");
    var status = box.querySelector(".pod-tr-status");
    var segs = Array.prototype.slice.call(box.querySelectorAll(".pod-tr-seg"));
    if (!input || !segs.length) return;

    var indexed = segs.map(function (el) {
      return { el: el, text: normAr(el.textContent) };
    });

    input.addEventListener("input", function () {
      var q = normAr(input.value);
      var shown = 0;
      indexed.forEach(function (item) {
        var match = !q || item.text.indexOf(q) !== -1;
        item.el.hidden = !match;
        if (match) shown++;
      });
      if (status) {
        status.textContent = q
          ? (shown ? "النتائج: " + shown + " من " + segs.length : "لا توجد نتائج مطابقة")
          : "";
      }
    });
  });
})();
