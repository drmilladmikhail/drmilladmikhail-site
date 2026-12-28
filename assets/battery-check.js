(() => {
  const root = document.getElementById("bc-app");
  if (!root) return;

  const DIMENSIONS = {
    body:   { key: "body",   label: "الجسم والنوم",      short: "الجسم والنوم" },
    mind:   { key: "mind",   label: "الصفاء الذهني",     short: "الصفاء الذهني" },
    heart:  { key: "heart",  label: "السعة العاطفية",    short: "المشاعر والتحمّل" },
    bounds: { key: "bounds", label: "العلاقات والحدود",  short: "العلاقات والحدود" }
  };

  const QUESTIONS = [
    {
      dim: "body",
      text: "لما بتصحى من النوم الأيام دي، جسمك بيبقى حاسس بإيه؟",
      options: [
        { score: 3, label: "فايق نسبيًا وعندي طاقة أبدأ يومي" },
        { score: 2, label: "بقوم محتاج وقت طويل وقهوة عشان أفوق" },
        { score: 1, label: "بصحى حاسس إني مانمتش أصلًا وجسمي تقيل" },
        { score: 0, label: "منهك طول اليوم حتى لو نمت ساعات كتير" }
      ]
    },
    {
      dim: "body",
      text: "جسمك بيبعتلك إشارات شد أو تعب الفترة دي (كتاف مشدودة، صداع، أو ثقل)؟",
      options: [
        { score: 3, label: "نادرًا، جسمي مرتاح أغلب الوقت" },
        { score: 2, label: "أحيانًا آخر اليوم أو مع ضغط الشغل" },
        { score: 1, label: "كتير، وبحس إني شادد أعصابي من غير ما أخد بالي" },
        { score: 0, label: "تقريبًا كل يوم، حاسس إن جسمي شايل حمل تقيل" }
      ]
    },
    {
      dim: "mind",
      text: "دماغك عاملة إزاي دلوقتي لما تحاول تركز أو تاخد قرار بسيط؟",
      options: [
        { score: 3, label: "رايقة وبعرف أرتّب أفكاري بسهولة" },
        { score: 2, label: "فيها شوية دوشة بس بعرف أمشّي يومي" },
        { score: 1, label: "مشتّت جدًا وأبسط قرار بياخد مني مجهود" },
        { score: 0, label: "حاسس بضباب وتعب ذهني ومش قادر أفكر في حاجة" }
      ]
    },
    {
      dim: "mind",
      text: "الأفكار الكتير والقلق على اللي جاي واخدين مساحة قد إيه من يومك؟",
      options: [
        { score: 3, label: "قليلة، وبعرف أفصل وأرتاح لما اليوم يخلص" },
        { score: 2, label: "بتيجي وتروح بس مش بتوقفني" },
        { score: 1, label: "شغّالة في الخلفية أغلب الوقت زي تابات مفتوحة" },
        { score: 0, label: "مش بتقف خالص حتى وقت النوم أو الراحة" }
      ]
    },
    {
      dim: "heart",
      text: "قدرتك على تحمّل المواقف الصغيرة المزعجة (زحمة، تأخير، رسالة متوترة) عاملة إيه؟",
      options: [
        { score: 3, label: "بالي طويل وبعرف أعدّيها بهدوء" },
        { score: 2, label: "بستحمل بس بحس بضيق جوايا" },
        { score: 1, label: "خلقي ضيق جدًا وأصغر حاجة بتعصبني أو تخنقني" },
        { score: 0, label: "حاسس إني «طافح» ومش مستحمل كلمة زيادة أو بقيت مخدّر" }
      ]
    },
    {
      dim: "heart",
      text: "إمتى آخر مرة استمتعت بحاجة بسيطة بتحبها من غير ما تحس بالذنب؟",
      options: [
        { score: 3, label: "قريب جدًا، ولسه بعرف أستمتع بلحظاتي" },
        { score: 2, label: "من كام يوم، بس كانت لحظات سريعة" },
        { score: 1, label: "مش فاكر، حتى وقت الراحة بحس إني مقصّر" },
        { score: 0, label: "بقالي فترة طويلة حاسس إن مفيش حاجة بتفرحني" }
      ]
    },
    {
      dim: "bounds",
      text: "لما حد يطلب منك حاجة وإنت تعبان أو مش فاضي، رد فعلك الأغلب إيه؟",
      options: [
        { score: 3, label: "بعتذر بلطف ووضوح من غير ما أأنّب نفسي" },
        { score: 2, label: "أحيانًا بقول لأ بس بفضل شايل همّ زعلهم" },
        { score: 1, label: "بوافق على حساب نفسي وبعدها أندم وأتعب" },
        { score: 0, label: "بعمل لكل الناس كل حاجة ومفيش حد شايف إني خلصت" }
      ]
    },
    {
      dim: "bounds",
      text: "بعد ما تتكلم أو تقعد مع الناس اللي حواليك، بتخرج حاسس بإيه أغلب الوقت؟",
      options: [
        { score: 3, label: "مبسوط ومشحون وفيه ناس برتاح معاها" },
        { score: 2, label: "عادي، على حسب الشخص واليوم" },
        { score: 1, label: "مسحوب من طاقتي ومحتاج أقعد لوحدي فترة" },
        { score: 0, label: "بتهرّب من الرسائل والمكالمات عشان مفيش فيّ طاقة" }
      ]
    }
  ];

  const PROFILES = [
    {
      max: 20,
      title: "وضع التوفير الإجباري",
      badge: "بطاريتك على الحافة — محتاجة وقفة حقيقية",
      summary: "إنت شايل فوق طاقتك بقى لك فترة، وجسمك ومشاعرك بيبعتولك إنذار لطيف: «كفاية ضغط دلوقتي». الراحة في اللحظة دي مش دلع ولا تقصير؛ دي صيانة ضرورية عشان تقدر تكمل.",
      quote: "مش لازم أكون جاهز لكل الناس وأنا بطاريتي على 1% — راحتي النهارده ضرورة مش رفاهية.",
      accent: "#f08a7b"
    },
    {
      max: 40,
      title: "طاقة منخفضة… محتاج أفصل",
      badge: "شغّال بالاحتياطي — والضغط بيسحب منك بصمت",
      summary: "إنت لسه بتحاول تمشّي يومك وتعمل اللي عليك، بس التكلفة النفسية بقت عالية. في حاجة أو اتنين بيسحبوا شحنك أسرع من اللي بتاخده — ومحتاج تخفف الإيقاع شوية الأسبوع ده.",
      quote: "أنا مش كسلان… أنا بس بقالي كتير بدّي من غير ما أشحن.",
      accent: "#f2be6b"
    },
    {
      max: 62,
      title: "نص شحن… ماشي على الحافة",
      badge: "قادر تكمل — بس محتاج تحمي حدودك",
      summary: "طاقتك في المنطقة المتوسطة: لا هي منهارة ولا هي مرتاحة. الأيام العادية بتعدّي، لكن أي ضغط مفاجئ ممكن يخلّي بطاريتك تقع بسرعة. شوية تنظيم لراحتك وحدودك هيفرقوا معاك جدًا.",
      quote: "مش كل حاجة مستعجلة تستاهل تاخد من هدوئي النهارده.",
      accent: "#e5b963"
    },
    {
      max: 80,
      title: "طاقة متوازنة وثابتة",
      badge: "إيقاع صحي — حافظ على عادات الشحن بتاعتك",
      summary: "عندك قدر كويس من الوعي والاتزان النفسي الأيام دي. بتعرف تمشّي يومك وتاخد نفسك، ومع ذلك خليك منتبه لأضعف نقطة في الجوانب الأربعة عشان تفضل محافظ على المستوى ده.",
      quote: "الهدوء مش إن الحياة تبقى من غير مشاكل… الهدوء إني أعرف أرجع لنفسي.",
      accent: "#74e0c0"
    },
    {
      max: 100,
      title: "بطاريتي مشحونة ورايقة",
      badge: "مساحة نفسية حلوة — استثمرها بذكاء",
      summary: "طاقتك النفسية والجسدية في حالة جميلة جدًا النهارده. ده وقت رائع تستمتع بيه باللحظة، وتثبّت العادات البسيطة اللي وصلتك للحالة دي، من غير ما تستهلك نفسك مرة واحدة.",
      quote: "لما بطاريتي تكون مشحونة، بعرف أدي بحب من غير ما أستنزف نفسي.",
      accent: "#6ae6b8"
    }
  ];

  const DIM_TIPS = {
    body: {
      title: "أول خطوة شحن النهارده (للجسم والنوم):",
      text: "اعمل «إغلاق هادئ» قبل النوم بـ 30 دقيقة من غير شاشات، ورخّي كتافك وفكّك دلوقتي مع 3 أنفاس بطيئة (شهيق 4 ثواني، زفير 6 ثواني). جسمك محتاج إشارة أمان مش مجرد ساعات نوم."
    },
    mind: {
      title: "أول خطوة شحن النهارده (لتهدئة دوشة الدماغ):",
      text: "اكتب كل اللي شاغل بالك على ورقة في دقيقتين واختار «حاجة واحدة بس» تعملها النهارده وأجّل الباقي لبكرة. دماغك بتتعب من التفتيح المستمر أكتر من الشغل نفسه."
    },
    heart: {
      title: "أول خطوة شحن النهارده (للسعة العاطفية):",
      text: "اسمح لنفسك بـ 15 دقيقة النهارده تعمل فيها حاجة بسيطة بتحبها بدون أي إنتاجية وبدون ذنب، واسأل نفسك بلطف: «أنا محتاج إيه دلوقتي؟» بدل ما تلوم نفسك على تعبك."
    },
    bounds: {
      title: "أول خطوة شحن النهارده (للحدود والعلاقات):",
      text: "اختار طلب واحد مش عاجل النهارده وجرب تقول بلطف: «نفسي أساعدك، بس النهارده مش هقدر». الحفاظ على طاقتك مش أنانية؛ ده اللي بيخلّيك موجود بصدق بعد كده."
    }
  };

  const CARD_THEMES = {
    navy: {
      bgTop: "#0b1322", bgMid: "#111f36", bgBot: "#0c2529",
      glow: "rgba(33, 128, 114, 0.34)", glow2: "rgba(229, 185, 99, 0.16)",
      panelBg: "rgba(255, 255, 255, 0.055)", panelBorder: "rgba(255, 255, 255, 0.13)",
      textPrimary: "#f7f3ea", textSecondary: "#c2d0e2", gold: "#e5b963",
      barBg: "rgba(255, 255, 255, 0.11)", batteryStroke: "rgba(247, 243, 234, 0.85)", logoBg: "#122139"
    },
    emerald: {
      bgTop: "#091c1b", bgMid: "#0e2b29", bgBot: "#0a1721",
      glow: "rgba(116, 224, 192, 0.24)", glow2: "rgba(229, 185, 99, 0.14)",
      panelBg: "rgba(255, 255, 255, 0.06)", panelBorder: "rgba(116, 224, 192, 0.22)",
      textPrimary: "#f4faf8", textSecondary: "#b8d7d0", gold: "#ecc472",
      barBg: "rgba(255, 255, 255, 0.12)", batteryStroke: "rgba(244, 250, 248, 0.85)", logoBg: "#0d2524"
    },
    cream: {
      bgTop: "#f9f5ec", bgMid: "#f3ecdd", bgBot: "#eae1ce",
      glow: "rgba(22, 108, 96, 0.11)", glow2: "rgba(196, 145, 55, 0.15)",
      panelBg: "rgba(17, 31, 54, 0.045)", panelBorder: "rgba(17, 31, 54, 0.12)",
      textPrimary: "#122138", textSecondary: "#4b5b70", gold: "#9c6d1b",
      barBg: "rgba(17, 31, 54, 0.1)", batteryStroke: "#182944", logoBg: "#122138"
    }
  };

  const state = {
    index: 0,
    answers: new Array(QUESTIONS.length).fill(null),
    format: "story",
    theme: "navy",
    userName: "",
    showDetails: true,
    result: null
  };

  const screens = {
    intro: document.getElementById("bc-screen-intro"),
    quiz: document.getElementById("bc-screen-quiz"),
    result: document.getElementById("bc-screen-result")
  };

  const elDimTag = document.getElementById("bc-dim-tag");
  const elStepCounter = document.getElementById("bc-step-counter");
  const elProgressBar = document.getElementById("bc-progress-bar");
  const elProgressTrack = document.getElementById("bc-progress-track");
  const elQuestion = document.getElementById("bc-question");
  const elOptions = document.getElementById("bc-options");
  const btnPrev = document.getElementById("bc-btn-prev");
  const btnNext = document.getElementById("bc-btn-next");
  const canvas = document.getElementById("bc-share-canvas");
  const ctx = canvas.getContext("2d");
  const elToast = document.getElementById("bc-toast");

  const heroSamples = [
    { pct: 18, label: "وضع التوفير الإجباري", color: "linear-gradient(90deg, #f08a7b, #f2be6b)" },
    { pct: 34, label: "بطاريتي منخفضة… محتاج أفصل", color: "linear-gradient(90deg, #e5b963, #f2be6b)" },
    { pct: 76, label: "طاقة متوازنة وثابتة", color: "linear-gradient(90deg, #e5b963, #74e0c0)" }
  ];
  let heroTick = 1;
  setInterval(() => {
    if (!screens.intro.classList.contains("active")) return;
    const s = heroSamples[heroTick % heroSamples.length];
    heroTick++;
    const fill = document.getElementById("bc-hero-fill");
    const pct = document.getElementById("bc-hero-pct");
    const lab = document.getElementById("bc-hero-label");
    if (fill) { fill.style.width = s.pct + "%"; fill.style.background = s.color; }
    if (pct) pct.textContent = s.pct + "%";
    if (lab) lab.textContent = s.label;
  }, 3200);

  function showScreen(name) {
    Object.keys(screens).forEach(k => screens[k].classList.toggle("active", k === name));
    root.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  function renderQuestion() {
    const q = QUESTIONS[state.index];
    const dim = DIMENSIONS[q.dim];
    elDimTag.textContent = dim.label;
    elStepCounter.textContent = `سؤال ${state.index + 1} من ${QUESTIONS.length}`;
    const pct = ((state.index + 1) / QUESTIONS.length) * 100;
    elProgressBar.style.width = pct + "%";
    elProgressTrack.setAttribute("aria-valuenow", String(state.index + 1));
    elQuestion.textContent = q.text;

    elOptions.innerHTML = "";
    q.options.forEach((opt) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "bc-opt" + (state.answers[state.index] === opt.score ? " selected" : "");
      btn.setAttribute("role", "radio");
      btn.setAttribute("aria-checked", state.answers[state.index] === opt.score ? "true" : "false");
      btn.innerHTML = `<span class="bc-radio" aria-hidden="true"></span><span>${opt.label}</span>`;
      btn.addEventListener("click", () => {
        state.answers[state.index] = opt.score;
        renderQuestion();
        setTimeout(() => {
          if (state.index < QUESTIONS.length - 1) {
            state.index++;
            renderQuestion();
          } else {
            computeAndShowResult();
          }
        }, 210);
      });
      elOptions.appendChild(btn);
    });

    btnPrev.disabled = state.index === 0;
    btnPrev.style.opacity = state.index === 0 ? "0.45" : "1";
    btnNext.disabled = state.answers[state.index] === null;
    btnNext.style.opacity = state.answers[state.index] === null ? "0.45" : "1";
    btnNext.textContent = state.index === QUESTIONS.length - 1 ? "عرض نتيجتي والكارت ←" : "السؤال التالي ←";
  }

  function computeResultFromAnswers(answersArr) {
    const totals = { body: 0, mind: 0, heart: 0, bounds: 0 };
    let sum = 0;
    QUESTIONS.forEach((q, idx) => {
      const val = answersArr[idx] ?? 1;
      totals[q.dim] += val;
      sum += val;
    });
    const percent = Math.max(1, Math.min(95, Math.round(1 + (sum / 24) * 94)));
    const dims = Object.keys(totals).map(key => {
      const score = totals[key];
      const p = Math.round(6 + (score / 6) * 90);
      return { key, label: DIMENSIONS[key].short, percent: p, score };
    });
    const lowestDim = [...dims].sort((a, b) => a.score - b.score)[0];
    const profile = PROFILES.find(pr => percent <= pr.max) || PROFILES[PROFILES.length - 1];
    return { percent, dims, lowestDim, profile, tip: DIM_TIPS[lowestDim.key] };
  }

  function barColor(pct) {
    if (pct <= 28) return "#f08a7b";
    if (pct <= 52) return "#f2be6b";
    if (pct <= 72) return "#e5b963";
    return "#74e0c0";
  }

  function computeAndShowResult(customAnswers) {
    const res = computeResultFromAnswers(customAnswers || state.answers);
    state.result = res;

    const pctEl = document.getElementById("bc-res-pct");
    pctEl.textContent = res.percent + "%";
    pctEl.style.color = res.profile.accent;

    document.getElementById("bc-res-title").textContent = res.profile.title;
    document.getElementById("bc-res-badge").textContent = res.profile.badge;
    document.getElementById("bc-res-summary").textContent = res.profile.summary;

    const barsWrap = document.getElementById("bc-breakdown-bars");
    barsWrap.innerHTML = "";
    res.dims.forEach(d => {
      const row = document.createElement("div");
      row.className = "bc-dim-row";
      const isLowest = d.key === res.lowestDim.key && res.percent < 82;
      row.innerHTML = `
        <div class="bc-dim-row-head">
          <span>${d.label}${isLowest ? ' <span style="color:#f2be6b;font-size:12px;">(أكتر جانب محتاج شحن)</span>' : ''}</span>
          <span class="bc-dim-pct">${d.percent}%</span>
        </div>
        <div class="bc-bar-bg">
          <div class="bc-bar-fill" style="width:${d.percent}%; background:${barColor(d.percent)};"></div>
        </div>
      `;
      barsWrap.appendChild(row);
    });

    document.getElementById("bc-tip-title").textContent = res.tip.title;
    document.getElementById("bc-tip-body").textContent = res.tip.text;
    document.getElementById("bc-crisis-box").classList.toggle("visible", res.percent <= 20);

    showScreen("result");
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(drawShareCard);
    }
    drawShareCard();
  }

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

  function wrapArabicText(c, text, x, y, maxWidth, lineHeight, align) {
    c.save();
    c.direction = "rtl";
    c.textAlign = align || "center";
    const words = text.split(/\s+/);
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
    lines.forEach((ln, idx) => c.fillText(ln, x, y + idx * lineHeight));
    c.restore();
    return lines.length * lineHeight;
  }

  function drawBrandMark(c, cx, cy, size, theme) {
    const half = size / 2;
    c.save();
    roundRectPath(c, cx - half, cy - half, size, size, size * 0.28);
    c.fillStyle = theme.logoBg;
    c.fill();
    c.lineWidth = 3;
    c.strokeStyle = theme.gold;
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

  function drawShareCard() {
    if (!state.result) return;
    const res = state.result;
    const isStory = state.format === "story";
    const W = 1080;
    const H = isStory ? 1920 : 1080;
    canvas.width = W;
    canvas.height = H;
    canvas.classList.toggle("square-preview", !isStory);

    const T = CARD_THEMES[state.theme];
    const FONT = '"IBM Plex Sans Arabic", "Segoe UI", Tahoma, sans-serif';

    const bgGrad = ctx.createLinearGradient(0, 0, W * 0.4, H);
    bgGrad.addColorStop(0, T.bgTop);
    bgGrad.addColorStop(0.55, T.bgMid);
    bgGrad.addColorStop(1, T.bgBot);
    ctx.fillStyle = bgGrad;
    ctx.fillRect(0, 0, W, H);

    const g1 = ctx.createRadialGradient(W * 0.18, H * 0.14, 20, W * 0.18, H * 0.14, W * 0.72);
    g1.addColorStop(0, T.glow);
    g1.addColorStop(1, "transparent");
    ctx.fillStyle = g1;
    ctx.fillRect(0, 0, W, H);

    const g2 = ctx.createRadialGradient(W * 0.86, H * 0.82, 20, W * 0.86, H * 0.82, W * 0.65);
    g2.addColorStop(0, T.glow2);
    g2.addColorStop(1, "transparent");
    ctx.fillStyle = g2;
    ctx.fillRect(0, 0, W, H);

    const pad = isStory ? 64 : 48;
    roundRectPath(ctx, pad, pad, W - pad * 2, H - pad * 2, 46);
    ctx.strokeStyle = T.panelBorder;
    ctx.lineWidth = 2.5;
    ctx.stroke();

    const topY = isStory ? 165 : 114;
    ctx.save();
    ctx.direction = "rtl";
    ctx.textAlign = "center";
    ctx.fillStyle = T.gold;
    ctx.font = `700 ${isStory ? 34 : 26}px ${FONT}`;
    const customName = state.userName.trim();
    ctx.fillText(customName ? `بطارية ${customName} النفسية النهارده` : "بطاريتي النفسية النهارده", W / 2, topY);
    ctx.restore();

    const batW = isStory ? 440 : 340;
    const batH = isStory ? 196 : 146;
    const batX = (W - batW) / 2;
    const batY = isStory ? 248 : 158;
    const capW = isStory ? 26 : 20;
    const capH = isStory ? 74 : 56;

    roundRectPath(ctx, batX - capW - 4, batY + (batH - capH) / 2, capW + 6, capH, 12);
    ctx.fillStyle = T.batteryStroke;
    ctx.fill();

    roundRectPath(ctx, batX, batY, batW, batH, 34);
    ctx.fillStyle = state.theme === "cream" ? "rgba(18, 33, 56, 0.06)" : "rgba(6, 12, 22, 0.52)";
    ctx.fill();
    ctx.lineWidth = isStory ? 9 : 7;
    ctx.strokeStyle = T.batteryStroke;
    ctx.stroke();

    const innerPad = isStory ? 20 : 16;
    const maxFillW = batW - innerPad * 2;
    const fillW = Math.max(isStory ? 38 : 30, Math.round((res.percent / 100) * maxFillW));
    const fillX = batX + batW - innerPad - fillW;
    roundRectPath(ctx, fillX, batY + innerPad, fillW, batH - innerPad * 2, 18);
    const fillGrad = ctx.createLinearGradient(fillX, batY, fillX + fillW, batY);
    fillGrad.addColorStop(0, res.profile.accent);
    fillGrad.addColorStop(1, state.theme === "cream" ? "#1d8c78" : "#e5b963");
    ctx.fillStyle = fillGrad;
    ctx.fill();

    const pctY = isStory ? 595 : 408;
    ctx.save();
    ctx.direction = "ltr";
    ctx.textAlign = "center";
    ctx.fillStyle = state.theme === "cream" ? "#122138" : T.textPrimary;
    ctx.font = `800 ${isStory ? 164 : 114}px ${FONT}`;
    ctx.fillText(`${res.percent}%`, W / 2, pctY);
    ctx.restore();

    const titleY = isStory ? 698 : 484;
    ctx.save();
    ctx.direction = "rtl";
    ctx.textAlign = "center";
    ctx.fillStyle = state.theme === "cream" ? "#0f4e45" : res.profile.accent;
    ctx.font = `800 ${isStory ? 58 : 42}px ${FONT}`;
    ctx.fillText(res.profile.title, W / 2, titleY);
    ctx.restore();

    const boxX = isStory ? 114 : 96;
    const boxW = W - boxX * 2;
    const quoteTopY = isStory ? 772 : 532;
    const quoteBoxH = isStory ? (state.showDetails ? 280 : 380) : (state.showDetails ? 174 : 265);

    roundRectPath(ctx, boxX, quoteTopY, boxW, quoteBoxH, 32);
    ctx.fillStyle = T.panelBg;
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = T.panelBorder;
    ctx.stroke();

    ctx.fillStyle = T.textPrimary;
    ctx.font = `600 ${isStory ? (state.showDetails ? 40 : 46) : (state.showDetails ? 30 : 36)}px ${FONT}`;
    const qLineH = isStory ? (state.showDetails ? 66 : 76) : (state.showDetails ? 48 : 58);
    const qStartY = quoteTopY + (isStory ? (state.showDetails ? 96 : 132) : (state.showDetails ? 68 : 102));
    wrapArabicText(ctx, `«${res.profile.quote}»`, W / 2, qStartY, boxW - 84, qLineH, "center");

    if (state.showDetails) {
      const detY = quoteTopY + quoteBoxH + (isStory ? 54 : 28);
      const detH = isStory ? 440 : 204;
      roundRectPath(ctx, boxX, detY, boxW, detH, 32);
      ctx.fillStyle = T.panelBg;
      ctx.fill();
      ctx.lineWidth = 2;
      ctx.strokeStyle = T.panelBorder;
      ctx.stroke();

      if (isStory) {
        ctx.save();
        ctx.direction = "rtl";
        ctx.textAlign = "right";
        ctx.fillStyle = T.gold;
        ctx.font = `700 30px ${FONT}`;
        ctx.fillText("توزيع طاقتي النهارده", boxX + boxW - 44, detY + 62);
        ctx.restore();

        res.dims.forEach((d, i) => {
          const rowY = detY + 118 + i * 80;
          ctx.save();
          ctx.direction = "rtl";
          ctx.textAlign = "right";
          ctx.fillStyle = T.textPrimary;
          ctx.font = `600 29px ${FONT}`;
          ctx.fillText(d.label, boxX + boxW - 44, rowY);

          ctx.direction = "ltr";
          ctx.textAlign = "left";
          ctx.fillStyle = T.textSecondary;
          ctx.font = `700 27px ${FONT}`;
          ctx.fillText(`${d.percent}%`, boxX + 44, rowY);
          ctx.restore();

          const barX = boxX + 44;
          const barW = boxW - 88;
          const barY = rowY + 18;
          roundRectPath(ctx, barX, barY, barW, 16, 8);
          ctx.fillStyle = T.barBg;
          ctx.fill();

          const fw = Math.max(24, Math.round((d.percent / 100) * barW));
          roundRectPath(ctx, barX + barW - fw, barY, fw, 16, 8);
          ctx.fillStyle = state.theme === "cream" && d.percent > 60 ? "#187a68" : barColor(d.percent);
          ctx.fill();
        });
      } else {
        const colGap = 36;
        const colW = (boxW - 80 - colGap) / 2;
        res.dims.forEach((d, i) => {
          const col = i % 2;
          const row = Math.floor(i / 2);
          const cellX = col === 0 ? boxX + boxW - 40 - colW : boxX + 40;
          const cellY = detY + 48 + row * 82;

          ctx.save();
          ctx.direction = "rtl";
          ctx.textAlign = "right";
          ctx.fillStyle = T.textPrimary;
          ctx.font = `600 24px ${FONT}`;
          ctx.fillText(d.label, cellX + colW, cellY);

          ctx.direction = "ltr";
          ctx.textAlign = "left";
          ctx.fillStyle = T.textSecondary;
          ctx.font = `700 22px ${FONT}`;
          ctx.fillText(`${d.percent}%`, cellX, cellY);
          ctx.restore();

          const barY = cellY + 16;
          roundRectPath(ctx, cellX, barY, colW, 13, 7);
          ctx.fillStyle = T.barBg;
          ctx.fill();

          const fw = Math.max(20, Math.round((d.percent / 100) * colW));
          roundRectPath(ctx, cellX + colW - fw, barY, fw, 13, 7);
          ctx.fillStyle = state.theme === "cream" && d.percent > 60 ? "#187a68" : barColor(d.percent);
          ctx.fill();
        });
      }
    }

    const footY = isStory ? H - 185 : H - 106;
    const logoSize = isStory ? 74 : 54;
    const logoX = W - pad - (isStory ? 84 : 62);
    drawBrandMark(ctx, logoX, footY, logoSize, T);

    ctx.save();
    ctx.direction = "rtl";
    ctx.textAlign = "right";
    ctx.fillStyle = T.textPrimary;
    ctx.font = `700 ${isStory ? 34 : 26}px ${FONT}`;
    ctx.fillText("د. ميلاد ميخائيل", logoX - logoSize / 2 - 22, footY - (isStory ? 8 : 5));

    ctx.fillStyle = T.textSecondary;
    ctx.font = `500 ${isStory ? 24 : 19}px ${FONT}`;
    ctx.fillText("اقيس بطاريتك مجانًا على الموقع", logoX - logoSize / 2 - 22, footY + (isStory ? 28 : 22));

    ctx.direction = "ltr";
    ctx.textAlign = "left";
    ctx.fillStyle = T.gold;
    ctx.font = `700 ${isStory ? 28 : 22}px ${FONT}`;
    ctx.fillText("drmilladmikhail.com", pad + (isStory ? 54 : 40), footY + 8);
    ctx.restore();
  }

  let toastTimer = null;
  function showToast(msg) {
    elToast.textContent = msg;
    elToast.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => elToast.classList.remove("show"), 3200);
  }

  function buildCaption() {
    const res = state.result;
    return `قست بطاريتي النفسية النهارده وطلعت ${res.percent}% (${res.profile.title}) 🔋\n«${res.profile.quote}»\n\nجرّب تقيس بطاريتك في دقيقة واحدة هنا:\nhttps://drmilladmikhail.com/battery-check/`;
  }

  document.getElementById("bc-btn-start").addEventListener("click", () => {
    state.index = 0;
    state.answers = new Array(QUESTIONS.length).fill(null);
    showScreen("quiz");
    renderQuestion();
  });

  document.getElementById("bc-btn-demo").addEventListener("click", () => {
    state.answers = [1, 1, 1, 1, 1, 1, 1, 1];
    computeAndShowResult(state.answers);
  });

  document.getElementById("bc-btn-exit").addEventListener("click", () => showScreen("intro"));

  btnPrev.addEventListener("click", () => {
    if (state.index > 0) { state.index--; renderQuestion(); }
  });

  btnNext.addEventListener("click", () => {
    if (state.answers[state.index] === null) return;
    if (state.index < QUESTIONS.length - 1) { state.index++; renderQuestion(); }
    else { computeAndShowResult(); }
  });

  document.getElementById("bc-btn-retake").addEventListener("click", () => {
    state.index = 0;
    state.answers = new Array(QUESTIONS.length).fill(null);
    showScreen("quiz");
    renderQuestion();
  });

  root.querySelectorAll("[data-bc-format]").forEach(btn => {
    btn.addEventListener("click", () => {
      state.format = btn.dataset.bcFormat;
      root.querySelectorAll("[data-bc-format]").forEach(b => b.classList.toggle("active", b === btn));
      drawShareCard();
    });
  });

  root.querySelectorAll("[data-bc-theme]").forEach(btn => {
    btn.addEventListener("click", () => {
      state.theme = btn.dataset.bcTheme;
      root.querySelectorAll("[data-bc-theme]").forEach(b => b.classList.toggle("active", b === btn));
      drawShareCard();
    });
  });

  document.getElementById("bc-name-input").addEventListener("input", (e) => {
    state.userName = e.target.value;
    drawShareCard();
  });

  document.getElementById("bc-toggle-details").addEventListener("change", (e) => {
    state.showDetails = e.target.checked;
    drawShareCard();
  });

  document.getElementById("bc-btn-download").addEventListener("click", () => {
    const link = document.createElement("a");
    link.download = `batareyaty-${state.result.percent}-${state.format}.png`;
    link.href = canvas.toDataURL("image/png");
    link.click();
    showToast("تم تحميل بطاقة النتيجة بجودة عالية!");
  });

  document.getElementById("bc-btn-share").addEventListener("click", async () => {
    const caption = buildCaption();
    try {
      const blob = await new Promise(resolve => canvas.toBlob(resolve, "image/png"));
      const file = new File([blob], `batareyaty-${state.result.percent}.png`, { type: "image/png" });
      if (navigator.canShare && navigator.canShare({ files: [file] })) {
        await navigator.share({ title: "بطاريتي النفسية النهارده", text: caption, files: [file] });
        showToast("تمت المشاركة بنجاح!");
        return;
      }
      if (navigator.share) {
        await navigator.share({ title: "بطاريتي النفسية النهارده", text: caption });
        showToast("تمت المشاركة!");
        return;
      }
    } catch (err) {
      if (err && err.name === "AbortError") return;
    }
    window.open("https://wa.me/?text=" + encodeURIComponent(caption), "_blank", "noopener");
    showToast("فُتح واتساب بالرسالة — وتقدر ترفق الصورة بعد تحميلها.");
  });

  document.getElementById("bc-btn-copy").addEventListener("click", async () => {
    const caption = buildCaption();
    try {
      await navigator.clipboard.writeText(caption);
      showToast("تم نسخ نص المشاركة لواتساب!");
    } catch {
      const ta = document.createElement("textarea");
      ta.value = caption;
      document.body.appendChild(ta);
      ta.select();
      document.execCommand("copy");
      document.body.removeChild(ta);
      showToast("تم نسخ نص المشاركة!");
    }
  });
})();
