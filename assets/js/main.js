/* PT Indopack Multi Perkasa — behavior + GSAP motion.
   Everything works without GSAP; animation is an enhancement only. */
(function () {
  "use strict";

  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var hasGsap = typeof window.gsap !== "undefined" && !reduce;
  if (hasGsap && window.ScrollTrigger) gsap.registerPlugin(ScrollTrigger);

  /* ---------- mobile navigation ---------- */
  var toggle = document.querySelector(".nav-toggle");
  var nav = document.getElementById("site-nav");
  function setNav(open) {
    if (!toggle || !nav) return;
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    nav.classList.toggle("is-open", open);
    document.body.style.overflow = open ? "hidden" : "";
  }
  if (toggle && nav) {
    toggle.addEventListener("click", function () { setNav(toggle.getAttribute("aria-expanded") !== "true"); });
    nav.addEventListener("click", function (e) { if (e.target.closest("a")) setNav(false); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("is-open")) { setNav(false); toggle.focus(); }
    });
    window.matchMedia("(min-width: 900px)").addEventListener("change", function (m) { if (m.matches) setNav(false); });
  }

  /* ---------- active section link on the home page ---------- */
  var links = Array.prototype.slice.call(document.querySelectorAll('.nav-list a'));
  var onHome = document.body.getAttribute("data-page") === "home";
  if (onHome && "IntersectionObserver" in window) {
    var map = {};
    links.forEach(function (a) {
      var h = a.getAttribute("href");
      if (h === "index.html") map.hero = a; else if (h.indexOf("#") > -1) map[h.split("#")[1]] = a;
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && map[en.target.id]) {
          links.forEach(function (a) { a.classList.remove("is-active"); });
          map[en.target.id].classList.add("is-active");
        }
      });
    }, { rootMargin: "-40% 0px -55% 0px" });
    Object.keys(map).forEach(function (id) { var el = document.getElementById(id); if (el) io.observe(el); });
  }

  /* ---------- company catalog: placeholder until the real PDF is supplied ---------- */
  var cfg = window.IMP_CATALOG;
  if (cfg && cfg.available && cfg.file) {
    var btn = document.querySelector("[data-catalog-btn]");
    if (btn) {
      var a = document.createElement("a");
      a.className = btn.className;
      a.href = cfg.file;
      a.target = "_blank";
      a.rel = "noopener";
      a.setAttribute("download", "");
      a.innerHTML = btn.innerHTML.replace(" (PDF pending)", "");
      btn.parentNode.replaceChild(a, btn);
    }
    var txt = document.querySelector("[data-catalog-text]");
    if (txt) txt.textContent = "Take a look at our full range. Download the PT Indopack Multi Perkasa product catalog.";
    var fb = document.querySelector("[data-catalog-fallback]");
    if (fb) fb.hidden = true;
    var foot = document.querySelectorAll("[data-catalog-footer]");
    Array.prototype.forEach.call(foot, function (f) {
      f.href = cfg.file; f.target = "_blank"; f.rel = "noopener"; f.textContent = "Download Company Catalog";
    });
  }

  /* ---------- catalog filter ---------- */
  var filterBar = document.querySelector("[data-filters]");
  var grid = document.getElementById("product-grid");
  if (filterBar && grid) {
    var cards = Array.prototype.slice.call(grid.querySelectorAll(".product-card"));
    var countEl = document.getElementById("catalog-count");
    var buttons = Array.prototype.slice.call(filterBar.querySelectorAll(".filter-btn"));

    var apply = function (cat, animate) {
      var show = cards.filter(function (c) { return cat === "all" || c.getAttribute("data-cat") === cat; });
      var hide = cards.filter(function (c) { return show.indexOf(c) === -1; });
      var finish = function () {
        hide.forEach(function (c) { c.hidden = true; });
        show.forEach(function (c) { c.hidden = false; });
        if (hasGsap && animate) {
          gsap.fromTo(show, { autoAlpha: 0, y: 14 }, { autoAlpha: 1, y: 0, duration: 0.4, ease: "power2.out", stagger: 0.04, clearProps: "opacity,visibility,transform" });
        }
        if (window.ScrollTrigger) ScrollTrigger.refresh();
      };
      if (countEl) countEl.textContent = show.length + (show.length === 1 ? " product" : " products");
      if (hasGsap && animate) {
        var visible = cards.filter(function (c) { return !c.hidden; });
        gsap.to(visible, { autoAlpha: 0, duration: 0.15, ease: "power1.in", onComplete: finish });
      } else { finish(); }
    };

    buttons.forEach(function (b) {
      b.addEventListener("click", function () {
        var cat = b.getAttribute("data-filter");
        buttons.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
        apply(cat, true);
        try { history.replaceState(null, "", (cat === "all" ? location.pathname : "?cat=" + cat) + "#products"); } catch (e) {}
      });
    });

    var m = /[?&]cat=([a-z]+)/.exec(location.search);
    var start = m && buttons.some(function (b) { return b.getAttribute("data-filter") === m[1]; }) ? m[1] : "all";
    buttons.forEach(function (x) { x.setAttribute("aria-pressed", String(x.getAttribute("data-filter") === start)); });
    apply(start, false);
  }

  /* ---------- product gallery thumbnails + spec lightbox ---------- */
  document.querySelectorAll("[data-gallery]").forEach(function (g) {
    var main = g.querySelector(".gallery-main img");
    g.querySelectorAll(".gallery-thumbs button").forEach(function (b) {
      b.addEventListener("click", function () {
        main.src = b.getAttribute("data-src");
        main.srcset = "";
        main.alt = b.getAttribute("data-alt");
        g.querySelectorAll(".gallery-thumbs button").forEach(function (x) { x.setAttribute("aria-current", String(x === b)); });
      });
    });
  });

  var box = document.getElementById("lightbox");
  if (box && typeof box.showModal === "function") {
    var boxImg = box.querySelector("img");
    var boxTitle = box.querySelector("[data-title]");
    document.querySelectorAll("[data-lightbox]").forEach(function (b) {
      b.addEventListener("click", function () {
        boxImg.src = b.getAttribute("data-lightbox");
        boxImg.alt = b.getAttribute("data-alt");
        boxTitle.textContent = b.getAttribute("data-alt");
        box.showModal();
      });
    });
    box.querySelector("[data-close]").addEventListener("click", function () { box.close(); });
    box.addEventListener("click", function (e) { if (e.target === box) box.close(); });
  } else {
    document.querySelectorAll("[data-lightbox]").forEach(function (b) {
      b.addEventListener("click", function () { window.open(b.getAttribute("data-lightbox"), "_blank", "noopener"); });
    });
  }

  /* ---------- GSAP motion ---------- */
  if (!hasGsap) return;

  // Hero: one orchestrated entrance.
  var heroItems = document.querySelectorAll(".hero h1, .hero p, .hero .hero-actions");
  if (heroItems.length) {
    var tl = gsap.timeline({ defaults: { ease: "power3.out" } });
    tl.from(heroItems, { autoAlpha: 0, y: 24, duration: 0.7, stagger: 0.12 }, 0.05);
    tl.from(".hero-media .photo", { autoAlpha: 0, clipPath: "inset(0 0 100% 0)", duration: 0.9 }, 0.1);
    tl.from(".hero-media .product-chip", { autoAlpha: 0, y: 28, duration: 0.6 }, 0.7);
  }

  if (!window.ScrollTrigger) return;

  // Section reveals: grouped by container so the stagger reads as one beat.
  gsap.utils.toArray("[data-reveal]").forEach(function (el) {
    gsap.from(el, { autoAlpha: 0, y: 24, duration: 0.7, ease: "power2.out", clearProps: "opacity,visibility,transform",
      scrollTrigger: { trigger: el, start: "top 88%", once: true } });
  });
  gsap.utils.toArray("[data-stagger]").forEach(function (group) {
    var kids = group.querySelectorAll(":scope > *:not([hidden])");
    gsap.from(kids, { autoAlpha: 0, y: 20, duration: 0.55, ease: "power2.out", stagger: 0.06, clearProps: "opacity,visibility,transform",
      scrollTrigger: { trigger: group, start: "top 85%", once: true } });
  });
  // Image reveal on the About photo.
  gsap.utils.toArray("[data-img-reveal]").forEach(function (el) {
    gsap.from(el, { clipPath: "inset(0 0 100% 0)", duration: 0.9, ease: "power3.out",
      scrollTrigger: { trigger: el, start: "top 85%", once: true } });
  });
})();
