(function () {
  "use strict";
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };

  // Menü (mobil)
  var tog = $(".nav-toggle"), nav = $("#nav");
  if (tog && nav) tog.addEventListener("click", function () {
    var open = nav.classList.toggle("open");
    tog.setAttribute("aria-expanded", open ? "true" : "false");
  });

  // Hell/Dunkel
  $$("[data-theme-switch]").forEach(function (b) {
    b.addEventListener("click", function () {
      var root = document.documentElement;
      var cur = root.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
      var next = cur === "dark" ? "light" : "dark";
      root.dataset.theme = next;
      try { localStorage.setItem("theme", next); } catch (_) {}
    });
  });

  // Videos erst nach Klick laden (youtube-nocookie)
  $$(".video-frame[data-yt]").forEach(function (f) {
    var b = $("button", f);
    b.addEventListener("click", function () {
      var id = f.getAttribute("data-yt");
      var i = document.createElement("iframe");
      i.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(id) + "?autoplay=1&rel=0";
      i.title = b.getAttribute("aria-label").replace("Video abspielen: ", "");
      i.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
      i.allowFullscreen = true;
      f.innerHTML = "";
      f.appendChild(i);
    });
  });

  // Forderungen: Volltextsuche
  var q = $("#q");
  if (q) {
    var items = $$(".demand");
    var norm = function (s) { return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, ""); };
    var escRe = function (s) { return s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"); };
    items.forEach(function (li) {
      var p = $("p", li);
      p.dataset.orig = p.innerHTML;
      li.dataset.txt = norm(p.textContent + " " + li.id.replace("f-", "").replace("-", "."));
    });
    var count = $("#count"), none = $("#none"), pre = $("#praeambel");
    var run = function () {
      var v = q.value.trim(), nv = norm(v), n = 0;
      items.forEach(function (li) {
        var p = $("p", li), hit = !nv || li.dataset.txt.indexOf(nv) > -1;
        li.hidden = !hit;
        if (hit) n++;
        p.innerHTML = p.dataset.orig;
        if (hit && v.length > 1) {
          try { p.innerHTML = p.dataset.orig.replace(new RegExp("(" + escRe(v) + ")", "gi"), "<mark>$1</mark>"); } catch (_) {}
        }
      });
      $$("[data-theme-block]").forEach(function (b) { b.hidden = !$$(".demand:not([hidden])", b).length; });
      if (pre) pre.hidden = !!nv;
      count.textContent = nv ? n + (n === 1 ? " Forderung passt" : " Forderungen passen") + " zu „" + v + "“" : "72 Forderungen";
      none.hidden = n > 0;
    };
    q.addEventListener("input", run);
    var all = $('[data-filter="all"]');
    if (all) all.addEventListener("click", function () { q.value = ""; run(); window.scrollTo({ top: 0, behavior: "smooth" }); });
    var m = location.hash.match(/^#suche=(.+)$/);
    if (m) { q.value = decodeURIComponent(m[1]); run(); }
  }

  // Chronik: Filter nach Art
  var kinds = $$("button[data-kind]"); // nur die Knöpfe; auch die Einträge tragen data-kind
  if (kinds.length && $(".timeline")) {
    kinds.forEach(function (c) {
      c.addEventListener("click", function () {
        var k = c.getAttribute("data-kind"), years = {};
        kinds.forEach(function (o) { o.setAttribute("aria-pressed", o === c ? "true" : "false"); });
        $$(".tl").forEach(function (li) {
          var show = k === "all" || li.getAttribute("data-kind") === k;
          li.hidden = !show;
          if (show) years[li.getAttribute("data-year")] = 1;
        });
        $$(".year-mark").forEach(function (y) { y.hidden = !years[y.getAttribute("data-year")]; });
      });
    });
  }
})();

// Parteien-Matrix: Filter
(function () {
  var btns = Array.prototype.slice.call(document.querySelectorAll("[data-mfilter]"));
  if (!btns.length) return;
  btns.forEach(function (b) {
    b.addEventListener("click", function () {
      var k = b.getAttribute("data-mfilter");
      btns.forEach(function (o) { o.setAttribute("aria-pressed", o === b ? "true" : "false"); });
      document.querySelectorAll("table.matrix").forEach(function (tbl) {
        var any = false;
        tbl.querySelectorAll("tbody tr").forEach(function (tr) {
          var show = k === "all" || (k === "mehr" && tr.dataset.mehr === "1") || (k === "nein" && tr.dataset.nein === "1");
          tr.hidden = !show; if (show) any = true;
        });
        var wrap = tbl.closest(".table-wrap"); wrap.hidden = !any;
        var h = wrap.previousElementSibling; if (h && h.hasAttribute("data-mt-head")) h.hidden = !any;
      });
    });
  });
})();

// Erklärvideo: spielt direkt in der ersten Sektion, an Stelle der Illustration (mobil im Hochformat)
(function () {
  var media = document.getElementById("video");
  if (!media) return;
  var hero = media.closest(".hero");
  var mobil = function () { return matchMedia("(max-width: 700px)").matches; };
  document.querySelectorAll("[data-video-open]").forEach(function (b) {
    b.addEventListener("click", function () {
      var box = media.querySelector(mobil() ? ".vh" : ".vq"), andere = media.querySelector(mobil() ? ".vq" : ".vh");
      andere.hidden = true; andere.querySelector("video").pause();
      box.hidden = false; hero.classList.add("playing");
      var v = box.querySelector("video");
      try { var p = v.play(); if (p && p.catch) p.catch(function () {}); } catch (_) {}
      var top = media.getBoundingClientRect().top + scrollY - (document.querySelector(".site-head") || { offsetHeight: 0 }).offsetHeight;
      if (Math.abs(scrollY - top) > 4) scrollTo({ top: top, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
      v.focus({ preventScroll: true });
    });
  });
})();
