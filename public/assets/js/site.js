/* Code Bunny — site experience layer.
   Progressive enhancement: every page is fully readable without this file.
   Uses (self-hosted) GSAP + ScrollTrigger + SplitText + Flip and Lenis when present. */
(function () {
  "use strict";
  var d = document, w = window, html = d.documentElement;
  var reduce = w.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var fine = w.matchMedia("(hover: hover) and (pointer: fine)").matches;
  var G = w.gsap, ST = w.ScrollTrigger, Split = w.SplitText, Flip = w.Flip;
  var fx = !!(G && ST) && !reduce;
  if (fx) G.registerPlugin(ST, Split || {}, Flip || {});
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };

  /* ---------------------------------------------------------------- light / dark switch
     The <head> picks the theme before paint (saved choice, else the device setting). This button
     flips it and remembers the choice; with no saved choice the site keeps following the device. */
  (function themeSwitch() {
    var meta = $('meta[name="theme-color"]');
    function isLight() { return html.getAttribute("data-theme") === "brand"; }
    function label() {
      var next = isLight() ? "dark" : "light";
      $$(".nav-theme").forEach(function (b) { b.setAttribute("aria-label", "Switch to " + next + " mode"); b.title = "Switch to " + next + " mode"; });
    }
    function apply(light) {
      html.setAttribute("data-theme", light ? "brand" : "dark");
      html.style.background = light ? "#ffffff" : "#0b0a09";
      html.style.colorScheme = light ? "light" : "dark";
      if (meta) meta.content = light ? "#ffffff" : "#14100d";
      label();
      try { d.dispatchEvent(new CustomEvent("cb:theme", { detail: { light: light } })); } catch (e) {}
    }
    label();
    d.addEventListener("click", function (e) {
      var b = e.target.closest && e.target.closest(".nav-theme"); if (!b) return;
      var light = !isLight();
      html.classList.add("theme-swap"); setTimeout(function () { html.classList.remove("theme-swap"); }, 400);
      apply(light);
      try { localStorage.setItem("cb-theme", light ? "light" : "dark"); } catch (e2) {}
    });
    var mq = w.matchMedia && w.matchMedia("(prefers-color-scheme: light)");
    function follow(e) { var saved = null; try { saved = localStorage.getItem("cb-theme"); } catch (x) {} if (!saved) apply(e.matches); }
    if (mq) { if (mq.addEventListener) mq.addEventListener("change", follow); else if (mq.addListener) mq.addListener(follow); }
  })();

  /* ---------------------------------------------------------------- smooth scroll */
  var lenis = null;
  if (fx && w.Lenis) {
    lenis = new w.Lenis({ duration: 1.15, easing: function (t) { return Math.min(1, 1.001 - Math.pow(2, -10 * t)); }, anchors: { offset: -80 }, autoRaf: false });
    lenis.on("scroll", ST.update);
    G.ticker.add(function (t) { lenis.raf(t * 1000); });
    G.ticker.lagSmoothing(0);
  }

  /* ---------------------------------------------------------------- nav + progress */
  var nav = $(".nav"), prog = d.createElement("div"), lastY = 0, drawer = null;
  prog.className = "progress"; prog.setAttribute("aria-hidden", "true"); d.body.appendChild(prog);
  function onScroll() {
    var y = w.scrollY, max = d.documentElement.scrollHeight - innerHeight;
    if (nav) {
      nav.classList.toggle("is-scrolled", y > 10);
      var open = drawer && drawer.classList.contains("is-open");
      nav.classList.toggle("is-hidden", !open && y > 480 && y > lastY + 2);
      if (y < lastY - 2 || y < 480) nav.classList.remove("is-hidden");
    }
    lastY = y;
    prog.style.transform = "scaleX(" + (max > 0 ? y / max : 0) + ")";
  }
  w.addEventListener("scroll", onScroll, { passive: true }); onScroll();

  var burger = $(".burger"); drawer = $("#drawer");
  function setDrawer(open) {
    if (!burger || !drawer) return;
    burger.setAttribute("aria-expanded", open ? "true" : "false");
    drawer.classList.toggle("is-open", open);
    drawer.setAttribute("aria-hidden", open ? "false" : "true");
    if (lenis) open ? lenis.stop() : lenis.start(); else d.body.style.overflow = open ? "hidden" : "";
    if (open && fx) G.from($$("#drawer a.big"), { yPercent: 60, opacity: 0, stagger: 0.05, duration: 0.7, ease: "expo.out" });
  }
  if (burger) burger.addEventListener("click", function () { setDrawer(burger.getAttribute("aria-expanded") !== "true"); });
  d.addEventListener("keydown", function (e) { if (e.key === "Escape") setDrawer(false); });
  if (drawer) $$("a", drawer).forEach(function (a) { a.addEventListener("click", function () { setDrawer(false); }); });

  /* ---------------------------------------------------------------- reveal (IO) */
  var rv = $$(".rv");
  if ("IntersectionObserver" in w && !reduce) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
    rv.forEach(function (el) { io.observe(el); });
  } else rv.forEach(function (el) { el.classList.add("in"); });

  /* ---------------------------------------------------------------- preloader
     The welcome animation and the hero headline are pure CSS, keyed to the "ld" class the head
     script sets before first paint. They start instantly and finish on time even if scripts are
     slow, blocked or fail. JS only tidies up afterwards. */
  function intro() {
    var aside = $(".hero-aside");
    if (aside) setTimeout(function () { aside.classList.add("drawn"); }, 900);
  }
  var since = function () { return w.performance && performance.now ? performance.now() : 0; };
  try { sessionStorage.setItem("cbv", "1"); } catch (e) {}
  if (html.classList.contains("ld")) {
    setTimeout(function () { html.classList.remove("is-loading"); }, Math.max(0, 3500 - since()));
    if ($(".hero")) setTimeout(intro, Math.max(0, 2900 - since()));
  } else {
    html.classList.remove("is-loading");
    if ($(".hero")) intro();
  }

  /* ---------------------------------------------------------------- page transitions */
  (function () {
    var pt = $(".pt"); if (!pt) return;
    var label = $(".pt-label", pt), seen = {};
    var NAMES = { "": "Home", work: "Work", services: "Services", industries: "Industries", templates: "Templates", blog: "Blog", about: "About", contact: "Contact", "free-website-preview": "Free preview", privacy: "Privacy" };
    function arrive() {   // the reveal itself is pure CSS (starts at first paint); JS only tidies up
      if (!html.classList.contains("pt-in")) return;
      setTimeout(function () { html.classList.remove("pt-in", "pt-reveal"); }, 1700);
    }
    arrive();
    w.addEventListener("pageshow", function (e) { if (e.persisted) html.classList.remove("pt-out", "pt-in", "pt-reveal"); });
    function eligible(a, e) {
      if (!a || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return null;
      if (a.target && a.target !== "_self") return null;
      if (a.hasAttribute("download") || a.getAttribute("rel") === "external") return null;
      var u; try { u = new URL(a.href, location.href); } catch (err) { return null; }
      if (u.origin !== location.origin || !/^https?:$/.test(u.protocol)) return null;
      if (/\.(xml|txt|pdf|png|jpe?g|webp|svg|zip|json)$/i.test(u.pathname)) return null;
      if (u.pathname === location.pathname && u.search === location.search) return null;   // same page / hash link
      return u;
    }
    if (reduce) return;
    d.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest("a[href]"), u = eligible(a, e);
      if (!u) return;
      e.preventDefault();
      var seg = u.pathname.split("/").filter(Boolean)[0] || "";
      label.textContent = NAMES[seg] || seg.replace(/-/g, " ");
      try { sessionStorage.setItem("cbpt", label.textContent); } catch (err) {}
      html.classList.remove("pt-in", "pt-reveal");
      html.classList.add("pt-out");
      setTimeout(function () { location.href = u.href; }, 950);
      // failsafe: if the navigation never happens (blocked, offline, cancelled), lift the curtain again
      setTimeout(function () { html.classList.remove("pt-out"); }, 7000);
    });
    function prefetch(e) {
      var a = e.target.closest && e.target.closest("a[href]"), u = a && eligible(a, { button: 0 });
      if (!u || seen[u.href]) return; seen[u.href] = 1;
      var l = d.createElement("link"); l.rel = "prefetch"; l.href = u.href; d.head.appendChild(l);
    }
    d.addEventListener("mouseover", prefetch, { passive: true });
    d.addEventListener("touchstart", prefetch, { passive: true });
  })();

  /* ---------------------------------------------------------------- WebGL hero */
  (function heroGL() {
    var c = $(".gl"); if (!c || reduce) return;
    // Nothing touches the GPU until the welcome animation is over: creating the context and
    // compiling the shader can stall the GPU for a moment, which froze the spinning welcome ring.
    function setup() {
    var gl = c.getContext("webgl", { antialias: false, alpha: false, powerPreference: "low-power" }); if (!gl) return;
    var vs = "attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}";
    var fs = "precision mediump float;uniform vec2 r;uniform float t;uniform vec2 m;uniform vec3 cI,cO,cH;" +
      "float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}" +
      "float n(vec2 p){vec2 i=floor(p),f=fract(p);vec2 u=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),u.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),u.x),u.y);}" +
      "float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<5;i++){v+=a*n(p);p*=2.03;a*=.5;}return v;}" +
      "void main(){vec2 uv=gl_FragCoord.xy/r;float k=r.x/r.y;vec2 p=uv;p.x*=k;vec2 mm=m;mm.x*=k;float tt=t*.05;" +
      "vec2 q=vec2(fbm(p*1.5+tt),fbm(p*1.5-tt+5.2));vec2 w=vec2(fbm(p*1.5+3.*q+vec2(1.7,9.2)+tt*1.4),fbm(p*1.5+3.*q+vec2(8.3,2.8)-tt));" +
      "float f=fbm(p*1.3+2.6*w);float dd=distance(p,mm);float glow=smoothstep(.85,0.,dd);" +
      "vec3 ink=cI;vec3 org=cO;vec3 hi=cH;" +
      "float band=smoothstep(.56,1.08,f+glow*.3);vec3 col=mix(ink,org*.42,band*.85);col=mix(col,hi*.7,pow(band,5.)*.55);col+=org*glow*.08;" +
      "col*=mix(.35,1.,smoothstep(.05,1.,uv.x*.85+uv.y*.35));col*=smoothstep(0.,.35,uv.y)*.6+.4;" +
      "col+=(h(gl_FragCoord.xy+fract(t))-.5)*.03;gl_FragColor=vec4(col,1.);}";
    function sh(type, src) { var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; }
    var pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, vs)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, fs)); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return;
    gl.useProgram(pr);
    var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    var loc = gl.getAttribLocation(pr, "p"); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    var uR = gl.getUniformLocation(pr, "r"), uT = gl.getUniformLocation(pr, "t"), uM = gl.getUniformLocation(pr, "m");
    // palette comes from the CSS theme tokens (--gl-base / --gl-a / --gl-b)
    function v3(cs, name, fb) { var a = (cs.getPropertyValue(name) || "").split(",").map(parseFloat); return a.length === 3 && !a.some(isNaN) ? a : fb; }
    function palette() {
      var cs = getComputedStyle(html);
      gl.uniform3fv(gl.getUniformLocation(pr, "cI"), v3(cs, "--gl-base", [0.043, 0.086, 0.157]));
      gl.uniform3fv(gl.getUniformLocation(pr, "cO"), v3(cs, "--gl-a", [0.79, 0.62, 0.33]));
      gl.uniform3fv(gl.getUniformLocation(pr, "cH"), v3(cs, "--gl-b", [0.95, 0.86, 0.64]));
    }
    palette(); d.addEventListener("cb:theme", palette);
    var mx = 0.72, my = 0.62, tx = mx, ty = my, vis = true, t0 = performance.now();
    function size() { var s = 0.4; c.width = Math.max(1, Math.round(c.clientWidth * s)); c.height = Math.max(1, Math.round(c.clientHeight * s)); gl.viewport(0, 0, c.width, c.height); }
    size(); w.addEventListener("resize", size);
    c.parentElement.addEventListener("mousemove", function (e) { var r = c.getBoundingClientRect(); tx = (e.clientX - r.left) / r.width; ty = 1 - (e.clientY - r.top) / r.height; });
    // one loop only, ~30fps, paused off-screen or in a background tab, and started only after the
    // welcome animation has finished so it never competes with it for the GPU or main thread
    var raf = 0, last = 0, started = false;
    function run() { return started && vis && !d.hidden; }
    function kick() { if (!raf && run()) raf = requestAnimationFrame(loop); }
    function loop(now) {
      raf = 0; if (!run()) return;
      if (now - last >= 33) {
        last = now;
        mx += (tx - mx) * 0.08; my += (ty - my) * 0.08;
        gl.uniform2f(uR, c.width, c.height); gl.uniform1f(uT, (now - t0) / 1000); gl.uniform2f(uM, mx, my);
        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      }
      kick();
    }
    new IntersectionObserver(function (es) { vis = es[0].isIntersecting; kick(); }).observe(c);
    d.addEventListener("visibilitychange", kick);
    started = true; c.classList.add("on"); kick();
    }
    var wait = html.classList.contains("ld") ? Math.max(0, 3600 - performance.now()) : 300;
    setTimeout(function () { if (w.requestIdleCallback) requestIdleCallback(setup, { timeout: 1200 }); else setup(); }, wait);
  })();

  /* ---------------------------------------------------------------- bento globe
     A dotted Earth (Natural Earth land, see tools/globe_dots.py) that turns slowly, with every
     client country at its real position and arcs flying out from the studio in India.
     Canvas 2D, ~30fps, only while on screen; drag to spin; one still frame for reduced motion. */
  (function globe() {
    var wrap = $(".globe-wrap"), c = wrap && $(".globe-c", wrap); if (!c || !c.getContext) return;
    var x2d = c.getContext("2d"), D = Math.PI / 180, dpr = 1, W = 0, H = 0, R = 0, cx = 0, cy = 0;
    function vec(lat, lon) { lat *= D; lon *= D; return [Math.cos(lat) * Math.sin(lon), Math.sin(lat), Math.cos(lat) * Math.cos(lon)]; }
    // [name, lat, lon, label side]  (the studio is the first entry)
    var places = [["India", 22.5, 79, 1], ["United States", 39.5, -98.5, 1], ["Canada", 57, -104, 1], ["United Kingdom", 53.5, -1.8, 1],
                  ["Ireland", 53.2, -8, -1], ["Australia", -25.5, 134, 1], ["New Zealand", -41.5, 173, 1]];
    var short = { "United States": "USA", "United Kingdom": "UK", "New Zealand": "NZ" };
    var pins = places.map(function (p) { return { name: short[p[0]] || p[0], v: vec(p[1], p[2]), side: p[3] }; });
    var hub = pins[0].v, arcs = pins.slice(1).map(function (p) {
      var b = p.v, dot = hub[0] * b[0] + hub[1] * b[1] + hub[2] * b[2], om = Math.acos(Math.max(-1, Math.min(1, dot))), so = Math.sin(om), pts = [];
      for (var i = 0; i <= 56; i++) {
        var t = i / 56, a1 = Math.sin((1 - t) * om) / so, a2 = Math.sin(t * om) / so, h = 1 + 0.16 * (om / Math.PI) * Math.sin(Math.PI * t);
        pts.push([(a1 * hub[0] + a2 * b[0]) * h, (a1 * hub[1] + a2 * b[1]) * h, (a1 * hub[2] + a2 * b[2]) * h]);
      }
      return pts;
    });
    // graticule: meridians every 30 degrees, parallels at +-60, +-30, 0
    var grat = [], k, j;
    for (k = -180; k < 180; k += 30) { var m = []; for (j = -90; j <= 90; j += 5) m.push(vec(j, k)); grat.push(m); }
    for (k = -60; k <= 60; k += 30) { var q = []; for (j = -180; j <= 180; j += 5) q.push(vec(k, j)); grat.push(q); }
    var land = null;  // Float32Array of unit vectors, loaded lazily
    function loadLand() {
      if (land || loadLand.busy) return; loadLand.busy = 1;
      var tag = $('script[src*="site.js"]'), v = tag && (tag.getAttribute("src").split("v=")[1] || "");
      var sc = d.createElement("script"); sc.src = "/assets/js/globe-dots.js" + (v ? "?v=" + v : ""); sc.async = true;
      sc.onload = function () {
        var rows = w.CB_GLOBE_DOTS || [], out = [];
        rows.forEach(function (r) {
          var bin = atob(r[2]), n = r[1];
          for (var i = 0; i < bin.length; i++) out.push.apply(out, vec(r[0], -180 + (bin.charCodeAt(i) + 0.5) * 360 / n));
        });
        land = new Float32Array(out); landIn = now(); draw();
      };
      d.head.appendChild(sc);
    }
    var lon0 = 45, lat0 = 20, spin = -6, vel = 0, dragging = false, lastX = 0, t0 = now(), landIn = 0, cosL, sinL, cosT, sinT;
    function now() { return w.performance ? performance.now() : Date.now(); }
    function prep() { var l = -lon0 * D, t = lat0 * D; cosL = Math.cos(l); sinL = Math.sin(l); cosT = Math.cos(t); sinT = Math.sin(t); }
    // rotate a globe-frame point into view space: [screenX, screenY, depth]
    function P(v, o) {
      var x = v[0] * cosL - v[2] * sinL, z1 = v[0] * sinL + v[2] * cosL, y = v[1] * cosT - z1 * sinT, z = v[1] * sinT + z1 * cosT;
      o[0] = cx + R * x; o[1] = cy - R * y; o[2] = z; o[3] = x * x + y * y; return o;
    }
    var tmp = [0, 0, 0, 0], tmp2 = [0, 0, 0, 0], font = (getComputedStyle(d.body).fontFamily || "system-ui");
    function size() {
      dpr = Math.min(w.devicePixelRatio || 1, 2);
      W = wrap.clientWidth; H = wrap.clientHeight; if (!W || !H) return;
      c.width = Math.round(W * dpr); c.height = Math.round(H * dpr);
      R = Math.min(W / 2 * 0.96, H / 2 * 0.86) * dpr; cx = c.width / 2; cy = c.height / 2 + R * 0.04;
      draw();
    }
    function draw() {
      if (!R) return;
      var g = x2d, t = (now() - t0) / 1000, i, n, a;
      prep(); g.clearRect(0, 0, c.width, c.height);
      // glow behind the planet
      var hal = g.createRadialGradient(cx, cy, R * 0.85, cx, cy, R * 1.3);
      hal.addColorStop(0, "rgba(242,146,40,.16)"); hal.addColorStop(1, "rgba(242,146,40,0)");
      g.fillStyle = hal; g.beginPath(); g.arc(cx, cy, R * 1.3, 0, 7); g.fill();
      // body
      var body = g.createRadialGradient(cx - R * 0.35, cy - R * 0.4, R * 0.1, cx, cy, R * 1.05);
      body.addColorStop(0, "#2a221c"); body.addColorStop(0.55, "#15110f"); body.addColorStop(1, "#0b0a09");
      g.fillStyle = body; g.beginPath(); g.arc(cx, cy, R, 0, 7); g.fill();
      // graticule (front half only)
      g.lineWidth = 0.8 * dpr; g.strokeStyle = "rgba(255,236,214,.07)"; g.beginPath();
      grat.forEach(function (line) {
        var on = false;
        line.forEach(function (v) { P(v, tmp); if (tmp[2] > 0) { if (on) g.lineTo(tmp[0], tmp[1]); else g.moveTo(tmp[0], tmp[1]); on = true; } else on = false; });
      });
      g.stroke();
      // land dots, dimmer toward the edge, in a few alpha batches
      if (land) {
        var fade = Math.min(1, (now() - landIn) / 700), rd = R * 0.0078, buckets = [[], [], [], [], []], v3 = [0, 0, 0];
        for (i = 0, n = land.length; i < n; i += 3) {
          v3[0] = land[i]; v3[1] = land[i + 1]; v3[2] = land[i + 2]; P(v3, tmp);
          if (tmp[2] > 0.04) buckets[Math.min(4, (tmp[2] * 5) | 0)].push(tmp[0], tmp[1]);
        }
        buckets.forEach(function (b, bi) {
          if (!b.length) return;
          g.fillStyle = "rgba(255,224,190," + ((0.14 + bi * 0.13) * fade).toFixed(3) + ")"; g.beginPath();
          for (var q = 0; q < b.length; q += 2) { g.moveTo(b[q] + rd, b[q + 1]); g.arc(b[q], b[q + 1], rd, 0, 6.3); }
          g.fill();
        });
      }
      // rim light
      g.lineWidth = 1 * dpr; g.strokeStyle = "rgba(255,236,214,.13)"; g.beginPath(); g.arc(cx, cy, R, 0, 7); g.stroke();
      // flight arcs from the studio, with a travelling spark on each
      g.lineCap = "round";
      arcs.forEach(function (pts, ai) {
        g.setLineDash([3 * dpr, 5 * dpr]); g.lineDashOffset = -t * 14 * dpr; g.lineWidth = 1.2 * dpr; g.strokeStyle = "rgba(255,181,101,.55)";
        g.beginPath(); var on = false;
        for (var q = 0; q < pts.length; q++) {
          P(pts[q], tmp); var vis = tmp[2] > 0 || tmp[3] > 1.0005;
          if (vis) { if (on) g.lineTo(tmp[0], tmp[1]); else g.moveTo(tmp[0], tmp[1]); on = true; } else on = false;
        }
        g.stroke(); g.setLineDash([]);
        var ph = ((t / 2.8) + ai * 0.19) % 1; P(pts[Math.round(ph * (pts.length - 1))], tmp);
        if (tmp[2] > 0 || tmp[3] > 1.0005) {
          var sp = g.createRadialGradient(tmp[0], tmp[1], 0, tmp[0], tmp[1], 7 * dpr);
          sp.addColorStop(0, "rgba(255,214,160,.95)"); sp.addColorStop(1, "rgba(242,146,40,0)");
          g.fillStyle = sp; g.beginPath(); g.arc(tmp[0], tmp[1], 7 * dpr, 0, 7); g.fill();
        }
      });
      // pins + labels
      g.font = "500 " + (11 * dpr) + "px " + font; g.textBaseline = "middle";
      pins.forEach(function (p, pi) {
        P(p.v, tmp2); if (tmp2[2] <= 0.02) return;
        a = Math.min(1, tmp2[2] / 0.25); var x = tmp2[0], y = tmp2[1], big = pi === 0, ph = ((t + pi * 0.45) / 2.6) % 1;
        g.strokeStyle = "rgba(242,146,40," + ((1 - ph) * 0.7 * a).toFixed(3) + ")"; g.lineWidth = 1.2 * dpr;
        g.beginPath(); g.arc(x, y, (4 + ph * (big ? 16 : 11)) * dpr, 0, 7); g.stroke();
        var gl = g.createRadialGradient(x, y, 0, x, y, 10 * dpr); gl.addColorStop(0, "rgba(242,146,40," + (0.5 * a) + ")"); gl.addColorStop(1, "rgba(242,146,40,0)");
        g.fillStyle = gl; g.beginPath(); g.arc(x, y, 10 * dpr, 0, 7); g.fill();
        g.fillStyle = "rgba(255,198,130," + a + ")"; g.beginPath(); g.arc(x, y, (big ? 4 : 3) * dpr, 0, 7); g.fill();
        if (a > 0.35) {
          g.fillStyle = "rgba(246,241,234," + (0.82 * a).toFixed(3) + ")"; g.textAlign = p.side > 0 ? "left" : "right";
          g.fillText(p.name, x + p.side * 9 * dpr, y);
        }
      });
    }
    var vis = false, raf = 0, last = 0, prev = 0, still = reduce;
    function tick(ts) {
      raf = 0; if (!vis || d.hidden) return;
      if (ts - last >= 33) {
        var dt = prev ? Math.min(0.1, (ts - prev) / 1000) : 0; prev = ts; last = ts;
        if (!dragging) { lon0 += (spin + vel) * dt; vel *= Math.pow(0.04, dt); }
        draw();
      }
      raf = requestAnimationFrame(tick);
    }
    function kick() { prev = 0; if (!raf && vis && !still && !d.hidden) raf = requestAnimationFrame(tick); }
    new IntersectionObserver(function (es) { vis = es[0].isIntersecting; if (vis) { loadLand(); kick(); } }, { rootMargin: "200px" }).observe(wrap);
    d.addEventListener("visibilitychange", kick);
    if (w.ResizeObserver) new ResizeObserver(size).observe(wrap); else w.addEventListener("resize", size);
    size();
    // drag to spin (horizontal only, so vertical page scrolling still works on phones)
    wrap.addEventListener("pointerdown", function (e) { dragging = true; lastX = e.clientX; vel = 0; try { wrap.setPointerCapture(e.pointerId); } catch (er) {} });
    wrap.addEventListener("pointermove", function (e) {
      if (!dragging) return; var dx = e.clientX - lastX; lastX = e.clientX;
      lon0 -= dx * 0.35; vel = -dx * 6; if (still) draw();
    });
    ["pointerup", "pointercancel"].forEach(function (ev) { wrap.addEventListener(ev, function () { dragging = false; }); });
  })();

  /* ---------------------------------------------------------------- GSAP scroll effects */
  if (fx) {
    // split-line heading reveals
    if (Split) {
      $$(".h2, .phero .h1:not(.h1-kw), .phero .h1-kw .h1-t, .cta .h1, .chat-quote").forEach(function (el) {
        Split.create(el, {
          type: "lines", mask: "lines", linesClass: "ln", autoSplit: true,
          onSplit: function (self) {
            return G.from(self.lines, { yPercent: 110, duration: 1.1, ease: "expo.out", stagger: 0.09, scrollTrigger: { trigger: el, start: "top 88%", once: true } });
          }
        });
      });
    }

    // image reveals + parallax
    $$(".wcard .media, .tpl-media, .founder-photo").forEach(function (m) {
      var img = $("img", m);
      G.fromTo(m, { clipPath: "inset(14% 8% 14% 8% round 28px)" }, { clipPath: "inset(0% 0% 0% 0% round 14px)", duration: 1.4, ease: "expo.out", clearProps: "clipPath", scrollTrigger: { trigger: m, start: "top 90%", once: true } });
      if (img) G.fromTo(img, { scale: 1.25 }, { scale: 1, duration: 1.8, ease: "expo.out", scrollTrigger: { trigger: m, start: "top 90%", once: true } });
    });

    // hero wall: flattens + zooms as you scroll
    var plane = $(".wall-plane");
    if (plane) {
      G.to(plane, { rotateX: 8, rotateZ: -2, scale: 1.12, yPercent: -6, ease: "none", scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true } });
      if (fine) $(".hero").addEventListener("mousemove", function (e) {
        G.to(".wall", { x: (e.clientX / innerWidth - 0.5) * -30, y: (e.clientY / innerHeight - 0.5) * -14, duration: 1.2, ease: "power3.out" });
      });
    }
    G.to(".hero-copy", { yPercent: -18, opacity: 0.25, ease: "none", scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true } });

    // marquee skew with scroll velocity
    var strip = $(".strip-track");
    if (strip) {
      var skewTo = G.quickTo(strip, "skewX", { duration: 0.5, ease: "power3" });
      ST.create({ onUpdate: function (s) { skewTo(G.utils.clamp(-12, 12, s.getVelocity() / -250)); } });
    }

    // horizontal work gallery (desktop)
    var mm = G.matchMedia();
    mm.add("(min-width: 900px)", function () {
      var hs = $(".hs"); if (!hs) return;
      var track = $(".hs-track", hs), pin = $(".hs-pin", hs), barI = $(".hs-bar i", hs), counter = $(".hs-counter", hs);
      var panels = $$(".hs-panel", track);
      hs.classList.add("hs-on");
      var dist = function () { return track.scrollWidth - innerWidth; };
      var tween = G.to(track, {
        x: function () { return -dist(); }, ease: "none",
        scrollTrigger: {
          trigger: pin, start: "top top", end: function () { return "+=" + dist(); }, pin: true, scrub: 0.8, invalidateOnRefresh: true, anticipatePin: 1,
          onUpdate: function (s) {
            barI.style.transform = "scaleX(" + s.progress + ")";
            counter.textContent = String(Math.min(panels.length, Math.floor(s.progress * panels.length) + 1)).padStart(2, "0") + " / " + String(panels.length).padStart(2, "0");
          }
        }
      });
      panels.forEach(function (p) {
        var img = $(".media img.desk", p);
        if (img) G.fromTo(img, { xPercent: 6 }, { xPercent: -6, ease: "none", scrollTrigger: { trigger: p, containerAnimation: tween, start: "left right", end: "right left", scrub: true } });
        var ph = $(".phone", p);
        if (ph) G.fromTo(ph, { yPercent: 30 }, { yPercent: -10, ease: "none", scrollTrigger: { trigger: p, containerAnimation: tween, start: "left right", end: "right left", scrub: true } });
      });
      return function () { hs.classList.remove("hs-on"); };
    });

    // process steps light up in sequence
    $$(".steps").forEach(function (list) {
      ST.create({ trigger: list, start: "top 75%", once: true, onEnter: function () {
        $$(".step", list).forEach(function (s, i) { setTimeout(function () { s.classList.add("lit"); }, i * 260); });
      } });
    });

    // footer word fills with orange
    var fb = $(".foot-big"), foot = $(".footer");
    if (fb && foot) {
      // reveal the footer from underneath the page when it fits in the viewport
      var fitFoot = function () { html.classList.toggle("foot-reveal", foot.offsetHeight <= innerHeight - 40 && innerWidth > 900); };
      fitFoot(); w.addEventListener("resize", fitFoot);
      var chars = $$(".fb-word i", fb);
      G.set(chars, { yPercent: 105, rotate: 6, opacity: 0 });
      G.timeline({ scrollTrigger: { trigger: fb, start: "top bottom", end: "bottom bottom", scrub: 0.8 } })
        .to(chars, { yPercent: 0, rotate: 0, opacity: 1, ease: "power3.out", stagger: 0.07, duration: 0.6 });
      // links in the footer columns stagger in
      $$(".foot-top > *", foot).forEach(function (col, i) {
        G.from(col, { y: 40, opacity: 0, duration: 0.9, ease: "expo.out", delay: i * 0.08, scrollTrigger: { trigger: foot, start: "top 85%", once: true } });
      });
    }

    // CTA glow breathes with scroll
    $$(".cta").forEach(function (c) { G.fromTo(c, { "--s": 0.6 }, { "--s": 1, scrollTrigger: { trigger: c, start: "top bottom", end: "center center", scrub: true } }); });

    w.addEventListener("load", function () { ST.refresh(); });
    if (d.fonts && d.fonts.ready) d.fonts.ready.then(function () { ST.refresh(); });
  }

  /* ---------------------------------------------------------------- count up */
  var nums = $$("[data-count]");
  if ("IntersectionObserver" in w && nums.length && !reduce) {
    var cio = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return; cio.unobserve(e.target);
        var el = e.target, to = +el.getAttribute("data-count"), sup = $("sup", el), supHTML = sup ? sup.outerHTML : "", t0 = null;
        (function step(t) { if (!t0) t0 = t; var p = Math.min((t - t0) / 1600, 1); el.innerHTML = Math.round(to * (1 - Math.pow(1 - p, 4))) + supHTML; if (p < 1) requestAnimationFrame(step); })(performance.now());
      });
    }, { threshold: 0.5 });
    nums.forEach(function (n) { cio.observe(n); });
  }

  /* ---------------------------------------------------------------- image fade-in */
  $$(".wb-img img, .show-frame img, .ind-shot img, .mosaic img, .wcard .media img, .bcard img").forEach(function (im) {
    if (im.complete && im.naturalWidth) return;
    im.classList.add("lazy-fade");
    var done = function () { im.classList.add("is-in"); };
    im.addEventListener("load", done, { once: true }); im.addEventListener("error", done, { once: true });
  });

  /* ---------------------------------------------------------------- bento bars */
  $$(".bx-bars").forEach(function (bx) {
    if (!("IntersectionObserver" in w) || reduce) return bx.classList.add("in");
    new IntersectionObserver(function (es, ob) { if (es[0].isIntersecting) { bx.classList.add("in"); ob.disconnect(); } }, { threshold: 0.4 }).observe(bx);
  });

  /* ---------------------------------------------------------------- WhatsApp chat playback */
  (function () {
    var chats = $$("[data-chat]");
    if (!chats.length) return;
    if (reduce || !("IntersectionObserver" in w)) { chats.forEach(function (c) { $$(".msg", c).forEach(function (m) { m.classList.add("show"); }); }); return; }
    chats.forEach(function (c) { c.classList.add("armed"); });
    function hearts(phone, n) {
      var box = $(".burst", phone); if (!box) return;
      for (var k = 0; k < (n || 3); k++) (function (k) {
        setTimeout(function () {
          var h = d.createElement("span"); h.className = "float-heart"; h.textContent = ["\u2764\ufe0f", "\ud83e\udde1", "\u2728"][k % 3];
          h.style.left = 55 + Math.random() * 30 + "%"; h.style.top = "70%"; h.style.setProperty("--dx", (Math.random() * 80 - 40) + "px");
          box.appendChild(h); setTimeout(function () { h.remove(); }, 1700);
        }, k * 140);
      })(k);
    }
    function playChat(chat, done) {
      var phone = chat.closest(".phone-x"), items = $$(".msg", chat), typing = $(".typing-b", chat), status = $(".status", phone), i = 0;
      phone.classList.add("live");
      (function next() {
        if (i >= items.length) { phone.classList.remove("live"); return setTimeout(done, 500); }
        var m = items[i++], inc = m.classList.contains("in"), wait = inc ? 260 : 170;
        if (inc) { typing.classList.add("on"); if (status) { status.textContent = "typing\u2026"; status.classList.add("typing"); } }
        setTimeout(function () {
          typing.classList.remove("on"); if (status) { status.textContent = "online"; status.classList.remove("typing"); }
          m.classList.add("show");
          if (inc) $$(".msg.out .ticks", chat).forEach(function (t) { t.classList.add("read"); });
          var r = m.getAttribute("data-react-on");
          if (r) { var tgt = $("#" + r); var re = tgt && $(".react", tgt); if (re) { re.classList.add("pop"); hearts(phone); } }
          if (m.classList.contains("star")) hearts(phone, 6);
          next();
        }, wait);
      })();
    }
    var played = false;
    new IntersectionObserver(function (es, ob) {
      if (!es[0].isIntersecting || played) return;
      played = true; ob.disconnect();
      chats.forEach(function (c, k) { setTimeout(function () { playChat(c, function () {}); }, k * 450); });
    }, { threshold: 0.2 }).observe(chats[0].closest(".phone-x"));
  })();

  /* ---------------------------------------------------------------- work filter (+Flip) */
  var chips = $$(".chip[data-filter]"), cards = $$(".grid-work .wcard");
  function applyFilter(f) {
    var state = fx && Flip ? Flip.getState(cards) : null;
    chips.forEach(function (c) { c.setAttribute("aria-pressed", c.getAttribute("data-filter") === f ? "true" : "false"); });
    cards.forEach(function (c) { c.hidden = !(f === "all" || c.getAttribute("data-cat") === f); });
    if (state) Flip.from(state, { duration: 0.7, ease: "expo.out", scale: true, absolute: true, onEnter: function (els) { return G.fromTo(els, { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.6 }); }, onLeave: function (els) { return G.to(els, { opacity: 0, scale: 0.9, duration: 0.4 }); }, onComplete: function () { ST && ST.refresh(); } });
    var live = $("#filter-live"); if (live) live.textContent = cards.filter(function (c) { return !c.hidden; }).length + " projects shown";
  }
  chips.forEach(function (c) {
    c.addEventListener("click", function () {
      var f = c.getAttribute("data-filter"); applyFilter(f);
      try { history.replaceState(null, "", f === "all" ? location.pathname : "#" + f); } catch (e) {}
    });
  });
  if (chips.length && location.hash) { var h = location.hash.slice(1); if ($('.chip[data-filter="' + h + '"]')) applyFilter(h); }

  /* ---------------------------------------------------------------- free-preview URL demo */
  $$("[data-url-demo]").forEach(function (demo) {
    var names = JSON.parse(demo.getAttribute("data-url-demo")), imgs = $$(".frame img", demo), typed = $(".typed", demo), i = 0, started = false;
    function typeName(s, cb) {
      if (reduce) { typed.textContent = s; return cb(); }
      var k = typed.textContent.length;
      (function del() {
        if (k > 0) { typed.textContent = typed.textContent.slice(0, --k); return setTimeout(del, 26); }
        var j = 0; (function add() { if (j <= s.length) { typed.textContent = s.slice(0, j++); setTimeout(add, 55); } else cb(); })();
      })();
    }
    var url = $(".ud-url", demo), cur = 0;
    function next() {
      demo.classList.add("building");
      typeName(names[i], function () {
        setTimeout(function () {
          demo.classList.remove("building");
          imgs.forEach(function (im) { im.classList.remove("prev"); });
          if (imgs[cur] !== imgs[i]) { imgs[cur].classList.remove("on"); imgs[cur].classList.add("prev"); }
          imgs[i].classList.add("on"); cur = i;
          if (url) url.textContent = names[i] + ".codebunny.net";
          demo.classList.remove("wiping"); void demo.offsetWidth; demo.classList.add("wiping");
          i = (i + 1) % names.length; setTimeout(next, 3200);
        }, reduce ? 0 : 500);
      });
    }
    if (!imgs.length) return;
    imgs[0].classList.add("on");
    if (reduce) return;
    i = 1;
    new IntersectionObserver(function (es, ob) { if (es[0].isIntersecting && !started) { started = true; ob.disconnect(); setTimeout(next, 1400); } }, { threshold: 0.3 }).observe(demo);
  });

  /* ---------------------------------------------------------------- bunny easter egg */
  $$(".cta-bunny, .brand .bunny-live").forEach(function (b) {
    b.addEventListener("click", function (e) {
      if (b.closest("a")) e.preventDefault();
      var r = b.getBoundingClientRect(), ox = r.left + r.width / 2, oy = r.top + r.height / 2;
      if (G) G.fromTo(b, { y: 0 }, { y: -40, duration: 0.3, ease: "power2.out", yoyo: true, repeat: 1 });
      for (var k = 0; k < 16; k++) {
        var p = d.createElement("span"); p.className = "particle"; p.textContent = ["🥕", "✦", "🐇", "✨"][k % 4];
        p.style.left = ox + "px"; p.style.top = oy + "px"; d.body.appendChild(p);
        var a = Math.random() * Math.PI * 2, dist = 80 + Math.random() * 160;
        if (G) G.to(p, { x: Math.cos(a) * dist, y: Math.sin(a) * dist - 60, rotation: Math.random() * 360, opacity: 0, duration: 1.2 + Math.random() * 0.6, ease: "power3.out", onComplete: (function (p) { return function () { p.remove(); }; })(p) });
        else setTimeout((function (p) { return function () { p.remove(); }; })(p), 50);
      }
      if (b.closest("a") && b.closest(".brand")) setTimeout(function () { location.href = "/"; }, 500);
    });
  });

  /* ---------------------------------------------------------------- forms */
  $$("form[data-form]").forEach(function (form) {
    var params = new URLSearchParams(location.search), modeInputs = $$('input[name="request"]', form);
    function setMode() { var v = $('input[name="request"]:checked', form) || $('input[type="hidden"][name="request"]', form); form.setAttribute("data-mode", v && v.value.indexOf("preview") > -1 ? "preview" : "project"); var mf = $(".more-fields", form); if (mf && form.getAttribute("data-mode") === "project") mf.open = true; }
    modeInputs.forEach(function (r) { r.addEventListener("change", setMode); });
    var site = params.get("site"), interest = params.get("interest"), svc = $('[name="service"]', form), msg = $('[name="message"]', form);
    if (site && modeInputs[1]) { modeInputs[1].checked = true; if (svc) svc.value = "Buy a ready-made site"; if (msg && !msg.value) msg.value = "Hi! I'm interested in buying " + site + ". "; }
    if ((interest === "build" || interest === "audit") && modeInputs[1]) { modeInputs[1].checked = true; if (interest === "audit" && svc) svc.value = "Free website & SEO audit"; }
    if (interest === "preview" && modeInputs[0]) modeInputs[0].checked = true;
    var more = $(".more-fields", form); if (more && (site || interest === "audit")) more.open = true;
    var src = $('[name="source"]', form); if (src) src.value = location.pathname;
    setMode();
    var status = $(".form-status", form), btn = $('button[type="submit"]', form);
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      if ($('[name="_honey"]', form).value) return;
      var data = Object.fromEntries(new FormData(form));
      data._subject = (form.getAttribute("data-mode") === "preview" ? "🐇 Free preview request — " : "🐇 New project enquiry — ") + (data.business || data.name || "");
      data.page = location.href;
      var label = btn.innerHTML; btn.disabled = true; btn.innerHTML = "Sending…";
      status.className = "form-status"; status.textContent = "";
      // never spin forever: give up after 20s and offer a pre-filled email instead
      var ctl = w.AbortController ? new AbortController() : null, timer = setTimeout(function () { if (ctl) ctl.abort(); }, 20000);
      var mailBody = Object.keys(data).filter(function (k) { return k.charAt(0) !== "_" && data[k]; }).map(function (k) { return k + ": " + data[k]; }).join("\n");
      var mailHref = "mailto:bhavansh@codebunny.net?subject=" + encodeURIComponent(data._subject) + "&body=" + encodeURIComponent(mailBody);
      fetch(form.getAttribute("action"), { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(data), signal: ctl ? ctl.signal : undefined })
        .then(function (r) { return r.ok ? r.json() : Promise.reject(r); })
        .then(function (j) { if (!j || !j.ok) throw new Error("not ok"); })
        .then(function () {
          status.className = "form-status ok";
          status.textContent = form.getAttribute("data-mode") === "preview"
            ? "Got it, thank you! We'll start on your free preview and email you a private link as soon as it's ready."
            : "Thanks, your message is in. You'll hear back from us personally, usually within one business day.";
          form.reset(); setMode();
          if (w.gtag) w.gtag("event", "generate_lead", { form: form.getAttribute("data-mode"), page: location.pathname });
        })
        .catch(function () {
          status.className = "form-status err";
          status.innerHTML = 'Sorry, that didn\'t go through. <a class="mail-fallback" style="text-decoration:underline">Send it by email instead</a> (your answers are already filled in) or message us on WhatsApp.';
          var a = $(".mail-fallback", status); if (a) a.href = mailHref;
        })
        .finally(function () { clearTimeout(timer); btn.disabled = false; btn.innerHTML = label; });
    });
  });

  /* ---------------------------------------------------------------- website cost calculator
     Market ranges only (never a Code Bunny quote). Results show with no email; the email step is optional. */
  $$(".calc[data-calc]").forEach(function (box) {
    var C; try { C = JSON.parse(box.getAttribute("data-calc")); } catch (e) { return; }
    var inF = $(".calc-in", box), used = false;
    function money(n) { n = Math.round(n / 50) * 50; return "$" + n.toLocaleString("en-US"); }
    function vals(name) { return $$('input[name="' + name + '"]:checked', inF).map(function (i) { return i.value; }); }
    function calc() {
      var size = (vals("size")[0] || "s"), design = (vals("design")[0] || "custom"), feats = vals("f"), extra = vals("x");
      var out = { fl: C.size[size].fl.slice(), ag: C.size[size].ag.slice() };
      ["fl", "ag"].forEach(function (k) {
        out[k][0] *= C.design[design][k]; out[k][1] *= C.design[design][k];
        feats.forEach(function (f) { out[k][0] += C.features[f][k][0]; out[k][1] += C.features[f][k][1]; });
        extra.forEach(function (x) { out[k][0] += C[x][k][0]; out[k][1] += C[x][k][1]; });
      });
      var sells = feats.some(function (f) { return C.features[f].diy === "store"; }), diy = C.diy[sells ? "store" : "basic"];
      var diyTxt = feats.indexOf("members") > -1 || feats.indexOf("calc") > -1 ? "Limited" : "$" + diy[0] + "–$" + diy[1] + "/mo";
      $('[data-out="diy"]', box).textContent = diyTxt;
      $('[data-out="fl"]', box).textContent = money(out.fl[0]) + "–" + money(out.fl[1]);
      $('[data-out="ag"]', box).textContent = money(out.ag[0]) + "–" + money(out.ag[1]) + (out.ag[1] >= 30000 ? "+" : "");
      $('[data-out="note"]', box).textContent = diyTxt === "Limited" ? "Builders can't easily do a members area or a custom calculator without paid add-ons." : "";
      box._summary = { size: C.size[size].label, design: design, features: feats.map(function (f) { return C.features[f].label; }).join(", ") || "none",
        extra: extra.join(", ") || "none", diy: diyTxt, freelancer: $('[data-out="fl"]', box).textContent, agency: $('[data-out="ag"]', box).textContent };
    }
    inF.addEventListener("change", function () {
      calc();
      if (!used) { used = true; if (w.gtag) w.gtag("event", "calculator_use", { page: location.pathname }); }
    });
    calc();
    var mf = $(".calc-mail-f", box);
    if (mf) mf.addEventListener("submit", function (e) {
      e.preventDefault();
      var st = $(".calc-mail-s", mf), em = $('[name="email"]', mf), btn = $('button[type="submit"]', mf);
      if (!em.value.trim() || !em.checkValidity()) { st.className = "calc-mail-s err"; st.textContent = "Please enter a valid email address."; em.focus(); return; }
      if ($('[name="_honey"]', mf).value) return;
      var s = box._summary || {}, data = Object.fromEntries(new FormData(mf));
      data.request = "Cost calculator: detailed estimate";
      data.message = (data.message ? data.message + "\n\n" : "") + "Calculator choices: " + s.size + ", " + s.design + " design. Features: " + s.features + ". Extra help: " + s.extra +
        ". Shown: DIY " + s.diy + ", freelancer " + s.freelancer + ", agency " + s.agency + ".";
      data.source = location.pathname; data.page = location.href;
      btn.disabled = true; st.className = "calc-mail-s"; st.textContent = "Sending…";
      fetch(mf.getAttribute("action"), { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(data) })
        .then(function (r) { return r.ok ? r.json() : Promise.reject(r); })
        .then(function (j) { if (!j || !j.ok) throw new Error("not ok"); })
        .then(function () {
          st.className = "calc-mail-s ok"; st.textContent = "Thanks! Bhavansh will email your detailed estimate, usually within one business day.";
          mf.reset();
          if (w.gtag) w.gtag("event", "generate_lead", { form: "cost-calculator", page: location.pathname });
        })
        .catch(function () { st.className = "calc-mail-s err"; st.textContent = "Sorry, that didn't go through. Please try again, or email bhavansh@codebunny.net."; })
        .finally(function () { btn.disabled = false; });
    });
  });

  /* ---------------------------------------------------------------- analytics: form starts and free downloads
     form_start: first time someone types in a lead form on this page (GA4's automatic version misses these
     fetch-based forms). freebie_download: any click on a free download (/downloads/...). */
  $$("form[data-form]").forEach(function (form) {
    var started = false;
    form.addEventListener("input", function () {
      if (started) return; started = true;
      if (w.gtag) w.gtag("event", "form_start", { form: form.getAttribute("data-mode"), page: location.pathname });
    });
  });
  d.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest('a[href*="/downloads/"]');
    if (!a || !w.gtag) return;
    var file = (a.getAttribute("href") || "").split("/").pop();
    w.gtag("event", "freebie_download", { file: file, freebie: a.getAttribute("data-freebie") || file, page: location.pathname });
  });

  /* ---------------------------------------------------------------- newsletter popup
     Opens at most once per visit, only after real reading (half the page scrolled, about to leave on
     desktop, or 45s on the page), never on the enquiry pages. Closing it keeps it away for 14 days;
     subscribing keeps it away for good. The footer "Newsletter" link opens it any time. */
  (function newsletter() {
    var box = $("#newsletter"); if (!box) return;
    var card = $(".nl-card", box), form = $("[data-nl-form]", box), input = $("#nl-email", box), status = $(".nl-status", box);
    var KEY = "cb-nl", last = null, isOpen = false;
    function get(store, k) { try { return w[store].getItem(k); } catch (e) { return null; } }
    function set(store, k, v) { try { w[store].setItem(k, v); } catch (e) {} }
    function blocked() {
      if (/^\/(free-website-preview|contact)\//.test(location.pathname) || d.title.indexOf("Page not found") === 0) return true;
      var s = get("localStorage", KEY);
      if (s === "subscribed") return true;
      if (s && Date.now() - (+s || 0) < 14 * 864e5) return true;
      return get("sessionStorage", KEY) === "shown";
    }
    function open(manual) {
      if (isOpen || (!manual && blocked())) return;
      isOpen = true; last = d.activeElement; set("sessionStorage", KEY, "shown");
      var src = $('[name="source"]', form); if (src) src.value = location.pathname;
      box.hidden = false; d.body.classList.add("nl-open");
      if (lenis) lenis.stop();
      requestAnimationFrame(function () { requestAnimationFrame(function () { box.classList.add("on"); }); });
      setTimeout(function () { (form.hidden ? $(".nl-x", box) : input).focus({ preventScroll: true }); }, 60);
    }
    function close() {
      if (!isOpen) return;
      isOpen = false; box.classList.remove("on"); d.body.classList.remove("nl-open");
      if (lenis) lenis.start();
      if (get("localStorage", KEY) !== "subscribed") set("localStorage", KEY, String(Date.now()));
      setTimeout(function () { if (!isOpen) box.hidden = true; }, reduce ? 0 : 320);
      if (last && last.focus) last.focus({ preventScroll: true });
    }
    $$("[data-nl-close]", box).forEach(function (el) { el.addEventListener("click", close); });
    $$("[data-nl-open]").forEach(function (el) { el.addEventListener("click", function (e) { e.preventDefault(); open(true); }); });
    d.addEventListener("keydown", function (e) {
      if (!isOpen) return;
      if (e.key === "Escape") { e.preventDefault(); close(); return; }
      if (e.key !== "Tab") return;
      var f = $$("button, input:not([type=hidden]):not(.hp), a[href]", card).filter(function (el) { return el.offsetParent !== null; });
      if (!f.length) return;
      var first = f[0], lastEl = f[f.length - 1];
      if (e.shiftKey && d.activeElement === first) { e.preventDefault(); lastEl.focus(); }
      else if (!e.shiftKey && d.activeElement === lastEl) { e.preventDefault(); first.focus(); }
    });

    // automatic triggers, armed after 8s so nobody is interrupted the moment they arrive
    if (!blocked()) {
      var armed = false;
      setTimeout(function () { armed = true; }, 8000);
      setTimeout(function () { if (!d.hidden) open(false); }, 45000);
      w.addEventListener("scroll", function () {
        if (!armed || isOpen) return;
        var max = d.documentElement.scrollHeight - innerHeight;
        if (max > 600 && w.scrollY / max > 0.5) open(false);
      }, { passive: true });
      if (fine) d.addEventListener("mouseout", function (e) {
        if (armed && !e.relatedTarget && e.clientY <= 0) open(false);
      });
    }

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      status.className = "nl-status"; status.textContent = "";
      if (!input.value.trim() || !input.checkValidity()) { status.className = "nl-status err"; status.textContent = "Please enter a valid email address."; input.focus(); return; }
      if ($('[name="_honey"]', form).value) return;
      var data = Object.fromEntries(new FormData(form)), btn = $('button[type="submit"]', form), label = btn.innerHTML;
      data.page = location.href;
      btn.disabled = true; btn.innerHTML = "Subscribing…";
      var ctl = w.AbortController ? new AbortController() : null, timer = setTimeout(function () { if (ctl) ctl.abort(); }, 20000);
      fetch(form.getAttribute("action"), { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(data), signal: ctl ? ctl.signal : undefined })
        .then(function (r) { return r.ok ? r.json() : Promise.reject(r); })
        .then(function (j) { if (!j || !j.ok) throw new Error("not ok"); })
        .then(function () {
          set("localStorage", KEY, "subscribed");
          form.hidden = true;
          status.className = "nl-status ok";
          status.textContent = "You're in. Thanks for subscribing! The next guide will land in your inbox.";
          if (w.gtag) w.gtag("event", "sign_up", { method: "newsletter", page: location.pathname });
          setTimeout(close, 4000);
        })
        .catch(function () {
          status.className = "nl-status err";
          status.textContent = "Sorry, that didn't go through. Please try again in a moment.";
        })
        .finally(function () { clearTimeout(timer); btn.disabled = false; btn.innerHTML = label; });
    });
  })();

  /* ---------------------------------------------------------------- article: TOC scroll-spy + sticky CTA */
  var toc = $$(".toc a");
  if (toc.length && "IntersectionObserver" in w) {
    var map = {}; toc.forEach(function (a) { map[a.getAttribute("href").slice(1)] = a; });
    var tio = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { toc.forEach(function (a) { a.classList.remove("on"); }); var a = map[e.target.id]; if (a) a.classList.add("on"); } });
    }, { rootMargin: "-20% 0px -70% 0px" });
    Object.keys(map).forEach(function (id) { var h = d.getElementById(id); if (h) tio.observe(h); });
  }
  var sticky = $(".sticky-cta");
  if (sticky) {
    var dismissed = false; try { dismissed = sessionStorage.getItem("cb-sticky") === "x"; } catch (e) {}
    var x1 = $(".sticky-cta .x", sticky);
    if (x1) x1.addEventListener("click", function () { sticky.classList.remove("on"); dismissed = true; try { sessionStorage.setItem("cb-sticky", "x"); } catch (e) {} });
    w.addEventListener("scroll", function () {
      if (dismissed) return;
      var max = d.documentElement.scrollHeight - innerHeight, p = w.scrollY / max;
      var nearForm = $(".article-end") && $(".article-end").getBoundingClientRect().top < innerHeight;
      sticky.classList.toggle("on", p > 0.25 && !nearForm);
    }, { passive: true });
  }

  /* ---------------------------------------------------------------- blog search */
  var bs = $("[data-blog-search]");
  if (bs) {
    var bcards = $$("[data-blog-grid] .bcard"), blive = $("#bsearch-live");
    bs.addEventListener("input", function () {
      var q = bs.value.trim().toLowerCase(), n = 0;
      bcards.forEach(function (c) { var hit = !q || c.getAttribute("data-title").indexOf(q) > -1 || c.textContent.toLowerCase().indexOf(q) > -1; c.hidden = !hit; if (hit) { n++; c.classList.add("in"); } });
      if (blive) blive.textContent = n + " articles found";
      if (ST) ST.refresh();
    });
  }

  /* ---------------------------------------------------------------- misc */
  $$("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });
  html.classList.add("ready");
  if (w.console && console.log) console.log("%c🐇 Code Bunny", "font:600 20px Georgia;color:#c99e54", "\nLike what you see? Let's build yours → https://web.codebunny.net/free-website-preview/");
})();
