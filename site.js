/* 鸠之巢 · 站点脚本
   只做渐进增强：不开 JS 也能读文字与走链接 */
(function () {
  "use strict";

  var doc = document;
  var root = doc.documentElement;
  root.classList.add("js");

  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var store = {
    get: function (k, d) {
      try { var v = localStorage.getItem(k); return v === null ? d : v; } catch (e) { return d; }
    },
    set: function (k, v) {
      try { localStorage.setItem(k, v); } catch (e) {}
    }
  };

  function escapeHtml(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  /* ---------- 年份 ---------- */
  doc.querySelectorAll("[data-year]").forEach(function (el) {
    el.textContent = String(new Date().getFullYear());
  });

  /* ---------- 当前导航 ---------- */
  var path = location.pathname.replace(/index\.html$/, "");
  if (path.charAt(path.length - 1) !== "/" && !/\.html$/.test(path)) path += "/";
  doc.querySelectorAll(".nav a[data-nav]").forEach(function (a) {
    var key = a.getAttribute("data-nav");
    var isActive =
      (key === "home" && (path === "/" || path === "")) ||
      (key === "works" && path === "/works.html") ||
      (key === "about" && path.indexOf("/about") === 0);
    if (isActive) a.setAttribute("aria-current", "page");
  });

  /* ---------- 开屏 ---------- */
  var gate = doc.getElementById("gate");
  if (gate) {
    var entered = false;
    var enter = function () {
      if (entered) return;
      entered = true;
      try { sessionStorage.setItem("nest:entered", "1"); } catch (e) {}
      gate.classList.add("is-leaving");
      setTimeout(function () {
        if (gate && gate.parentNode) gate.parentNode.removeChild(gate);
      }, reduceMotion ? 50 : 850);
      if (typeof startBgm === "function") startBgm();
    };
    var seen = false;
    try { seen = sessionStorage.getItem("nest:entered") === "1"; } catch (e) {}
    if (seen) {
      gate.classList.add("is-leaving");
      gate.setAttribute("aria-hidden", "true");
      setTimeout(function () {
        if (gate && gate.parentNode) gate.parentNode.removeChild(gate);
      }, reduceMotion ? 50 : 60);
    } else {
      var enterBtn = gate.querySelector("[data-enter]");
      if (enterBtn) enterBtn.addEventListener("click", enter);
      gate.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); enter(); }
      });
    }
  }

  /* ---------- 留声机 / 背景音乐 ----------
     bgm 文件：/bgm.mp3（没有时整条自动隐藏） */
  var gramophone = doc.getElementById("gramophone");
  var audio = null;
  function startBgm() {
    if (!gramophone || !audio || gramophone.hidden) return;
    if (store.get("nest:bgm", "on") !== "on") return;
    var p = audio.play();
    if (p && p.catch) p.catch(function () {});
  }
  if (gramophone) {
    audio = new Audio("/bgm.mp3");
    audio.loop = true;
    audio.preload = "metadata";
    audio.volume = 0.45;
    var btn = gramophone.querySelector("[data-bgm-toggle]");
    var state = gramophone.querySelector("[data-bgm-state]");
    var sync = function () {
      var on = !audio.paused;
      gramophone.classList.toggle("is-off", !on);
      if (btn) btn.textContent = on ? "暂停" : "播放";
      if (state) state.textContent = on ? "PLAYING" : "PAUSED";
    };
    audio.addEventListener("loadedmetadata", function () {
      gramophone.hidden = false;
      sync();
    });
    audio.addEventListener("error", function () {
      gramophone.hidden = true;
    });
    if (btn) {
      btn.addEventListener("click", function () {
        if (audio.paused) {
          audio.play().then(sync).catch(function () {});
        } else {
          audio.pause(); sync();
        }
      });
    }
    audio.addEventListener("play", sync);
    audio.addEventListener("pause", sync);
    try { audio.load(); } catch (e) {}
  }

  /* ---------- 入场渐显 ---------- */
  var reveals = doc.querySelectorAll("[data-reveal]");
  if (reveals.length) {
    if (reduceMotion || !("IntersectionObserver" in window)) {
      reveals.forEach(function (el) { el.classList.add("is-in"); });
    } else {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting) {
            en.target.classList.add("is-in");
            io.unobserve(en.target);
          }
        });
      }, { threshold: 0.12, rootMargin: "0px 0px -8% 0px" });
      reveals.forEach(function (el) { io.observe(el); });
    }
  }

  /* ---------- 作品列表 ---------- */
  var worksBox = doc.getElementById("works");
  var chipsBox = doc.getElementById("chips");
  if (worksBox && chipsBox) {
    var worksData = null;

    function card(work) {
      var a = doc.createElement("a");
      a.className = "work";
      a.href = "/" + work.slug + ".html";
      a.setAttribute("data-tags", (work.tags || []).join(","));
      a.innerHTML =
        '<div class="work__top"><span>' + (work.id || "") + ' / ' + (work.date || "") + '</span>' +
        '<span class="work__tag">' + (work.type || "文本") + '</span></div>' +
        '<h2 class="work__title">' + work.title + '</h2>' +
        (work.author ? '<p class="work__author">作者 · ' + escapeHtml(work.author) + '</p>' : "") +
        (work.subtitle ? '<p class="work__sub">' + work.subtitle + '</p>' : "") +
        '<p class="work__summary">' + (work.summary || "") + '</p>' +
        '<span class="work__more">阅读全文 →</span>';
      return a;
    }

    function paint(tag) {
      var list = worksData || [];
      var shown = tag && tag !== "全部"
        ? list.filter(function (w) { return (w.tags || []).indexOf(tag) !== -1 || w.type === tag; })
        : list;
      worksBox.innerHTML = "";
      if (!shown.length) {
        var empty = doc.createElement("div");
        empty.className = "works-empty";
        empty.style.gridColumn = "1 / -1";
        empty.textContent = "这一格还空着。ARCHIVE EMPTY.";
        worksBox.appendChild(empty);
        return;
      }
      shown.forEach(function (w) { worksBox.appendChild(card(w)); });
    }

    function chips(tags) {
      chipsBox.innerHTML = "";
      tags.forEach(function (t, i) {
        var b = doc.createElement("button");
        b.type = "button";
        b.className = "chip";
        b.textContent = t;
        b.setAttribute("aria-pressed", i === 0 ? "true" : "false");
        b.addEventListener("click", function () {
          chipsBox.querySelectorAll(".chip").forEach(function (c) {
            c.setAttribute("aria-pressed", "false");
          });
          b.setAttribute("aria-pressed", "true");
          paint(t);
        });
        chipsBox.appendChild(b);
      });
    }

    fetch("/works.json", { cache: "no-cache" })
      .then(function (r) { if (!r.ok) throw new Error("fetch"); return r.json(); })
      .then(function (data) {
        worksData = data.works || [];
        var tags = ["全部"];
        worksData.forEach(function (w) {
          (w.tags || []).forEach(function (t) { if (tags.indexOf(t) === -1) tags.push(t); });
        });
        chips(tags);
        paint("全部");
      })
      .catch(function () {
        /* 拿不到数据就保留页面里的静态卡片，只接上筛选 */
        var cards = Array.prototype.slice.call(worksBox.querySelectorAll(".work"));
        var staticChips = chipsBox.querySelectorAll(".chip");
        staticChips.forEach(function (c) {
          c.addEventListener("click", function () {
            staticChips.forEach(function (x) { x.setAttribute("aria-pressed", "false"); });
            c.setAttribute("aria-pressed", "true");
            var t = c.textContent.trim();
            cards.forEach(function (el) {
              var tags = (el.getAttribute("data-tags") || "").split(",");
              var show = t === "全部" || tags.indexOf(t) !== -1;
              el.style.display = show ? "" : "none";
            });
          });
        });
      });
  }

  /* ---------- 正文阅读工具 ---------- */
  var prose = doc.querySelector(".prose");
  if (prose) {
    // 进度条
    var bar = doc.getElementById("progress");
    var onScroll = function () {
      var h = doc.documentElement;
      var total = h.scrollHeight - h.clientHeight;
      var pct = total > 0 ? (h.scrollTop / total) * 100 : 0;
      if (bar) bar.style.width = Math.min(100, Math.max(0, pct)) + "%";
    };
    doc.addEventListener("scroll", onScroll, { passive: true });
    onScroll();

    // 字号
    var sizes = [16, 17, 18, 19, 21, 23];
    var cur = parseInt(store.get("nest:fs", "1.1"), 10);
    if (!cur) cur = 1.1;
    var applyFs = function () {
      prose.style.setProperty("--fs", cur + "rem");
      store.set("nest:fs", String(cur));
    };
    applyFs();
    var inc = doc.querySelector("[data-fs-inc]");
    var dec = doc.querySelector("[data-fs-dec]");
    if (inc) inc.addEventListener("click", function () {
      cur = Math.min(1.5, Math.round((cur + 0.06) * 100) / 100); applyFs();
    });
    if (dec) dec.addEventListener("click", function () {
      cur = Math.max(0.95, Math.round((cur - 0.06) * 100) / 100); applyFs();
    });

    // 行距
    var lhBtn = doc.querySelector("[data-lh]");
    var lh = store.get("nest:lh", "2");
    prose.style.setProperty("--lh", lh);
    if (lhBtn) lhBtn.textContent = lh === "2" ? "行距 松" : "行距 紧";
    if (lhBtn) lhBtn.addEventListener("click", function () {
      lh = lh === "2" ? "2.3" : "2";
      prose.style.setProperty("--lh", lh);
      lhBtn.textContent = lh === "2" ? "行距 松" : "行距 紧";
      store.set("nest:lh", lh);
    });
  }

  /* ---------- 图片灯箱 ---------- */
  var lightbox = null;
  function openLightbox(src, alt) {
    if (!lightbox) {
      lightbox = doc.createElement("div");
      lightbox.className = "lightbox";
      lightbox.setAttribute("role", "dialog");
      lightbox.setAttribute("aria-modal", "true");
      lightbox.innerHTML = '<img alt="">';
      lightbox.addEventListener("click", closeLightbox);
      doc.body.appendChild(lightbox);
      doc.addEventListener("keydown", function (e) {
        if (e.key === "Escape") closeLightbox();
      });
    }
    var img = lightbox.querySelector("img");
    img.src = src;
    img.alt = alt || "";
    lightbox.classList.add("is-open");
  }
  function closeLightbox() {
    if (lightbox) lightbox.classList.remove("is-open");
  }
  doc.querySelectorAll(".prose img, .about-body img").forEach(function (img) {
    img.style.cursor = "zoom-in";
    img.addEventListener("click", function () { openLightbox(img.currentSrc || img.src, img.alt); });
  });
})();
