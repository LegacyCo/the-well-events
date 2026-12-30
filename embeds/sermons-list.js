/* The Well: newest messages from YouTube. Reads sermons.json, which updates itself. */
(function () {
  "use strict";
  var FEED = "https://legacyco.github.io/the-well-events/sermons.json";
  var CHANNEL = "https://www.youtube.com/@thewelllososos";
  var NS = "http://www.w3.org/2000/svg";
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text) n.textContent = text; return n; }
  function play() {
    var s = el("span", "play"), v = document.createElementNS(NS, "svg"), p = document.createElementNS(NS, "path");
    s.setAttribute("aria-hidden", "true"); v.setAttribute("viewBox", "0 0 24 24"); p.setAttribute("d", "M6 4l14 8-14 8z");
    v.appendChild(p); s.appendChild(v); return s;
  }
  function row(m) {
    var li = el("li"), a = el("a"), t = el("span");
    a.href = "https://www.youtube.com/watch?v=" + encodeURIComponent(m.id); a.target = "_blank"; a.rel = "noopener";
    var day = new Date(m.published).toLocaleDateString("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "America/Los_Angeles" });
    t.appendChild(el("h3", "", m.title));
    t.appendChild(el("span", "muted", [m.scripture, m.speaker, "Posted " + day].filter(Boolean).join(" \u00b7 ")));
    a.appendChild(play()); a.appendChild(t); a.appendChild(el("span", "yt", "YouTube")); li.appendChild(a); return li;
  }
  Array.prototype.forEach.call(document.querySelectorAll("[data-tw-sermons]"), function (box) {
    if (box.getAttribute("data-ready")) return;
    box.setAttribute("data-ready", "1");
    box.style.paddingBottom = "clamp(40px,6vw,72px)";
    var count = parseInt(box.getAttribute("data-count"), 10) || 10;
    fetch(FEED, { cache: "no-cache" }).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) {
      if (!d.sermons || !d.sermons.length) throw new Error("empty");
      var ul = el("ul", "arc"); d.sermons.slice(0, count).forEach(function (m) { ul.appendChild(row(m)); });
      box.textContent = ""; box.appendChild(ul);
    }).catch(function () {
      var p = el("p", "lede"), a = el("a", "", "Watch our messages on YouTube"); a.href = CHANNEL; a.target = "_blank"; a.rel = "noopener";
      p.appendChild(a); box.textContent = ""; box.appendChild(p);
    });
  });
})();
