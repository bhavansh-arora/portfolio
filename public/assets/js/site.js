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

  /* ---------------------------------------------------------------- preloader */
  var loader = $(".loader");
  function intro() {
    if (!fx) return;
    var h1 = $(".hero h1");
    if (h1 && Split) {
      $$(".line > span", h1).forEach(function (s) { s.style.animation = "none"; s.style.transform = "none"; });
      var sp = new Split(h1, { type: "chars", charsClass: "char" });
      G.from(sp.chars, { yPercent: 110, rotateX: -80, opacity: 0, transformOrigin: "50% 100%", stagger: 0.022, duration: 1.1, ease: "expo.out", delay: 0.05, onComplete: function () { sp.revert(); } });
    }
    var aside = $(".hero-aside");
    if (aside) setTimeout(function () { aside.classList.add("drawn"); }, 900);
  }
  if (loader && html.classList.contains("is-loading") && fx) {
    var pct = $(".ld-pct span", loader), o = { v: 0 }, ring = $(".ld-ring .p", loader), C = 2 * Math.PI * 56;
    var bw = $(".ld-bwrap", loader), word = $(".ld-wclip", loader), lock = $(".ld-lock", loader);
    var wordW = $(".ld-word", loader).offsetWidth, gapW = bw.offsetWidth / 3;
    ring.style.strokeDasharray = C; ring.style.strokeDashoffset = C;
    var finish = function () { html.classList.remove("is-loading"); try { sessionStorage.setItem("cbv", "1"); } catch (e) {} intro(); };
    var fly = function () {   // lock-up flies into the nav logo
      var nb = $(".nav .brand .bunny"), lb = $(".ld-bunny", loader);
      if (!nb || !lb) return;
      var r1 = lb.getBoundingClientRect(), r2 = nb.getBoundingClientRect(), k = r2.width / r1.width;
      G.to(lock, { x: "+=" + (r2.left - r1.left), y: "+=" + (r2.top - r1.top), scale: k, transformOrigin: "0% 0%", duration: 0.95, ease: "expo.inOut" });
    };
    G.timeline()
      .fromTo(".ld-bunny", { scale: 0, rotate: -25 }, { scale: 1.45, rotate: 0, duration: 0.8, ease: "back.out(2.2)" }, 0.05)
      .fromTo(".ld-ring", { scale: 1.45 }, { scale: 1.45, duration: 0.01 }, 0)
      .to(o, { v: 100, duration: 1.05, ease: "power2.inOut", onUpdate: function () { ring.style.strokeDashoffset = C * (1 - o.v / 100); pct.textContent = String(Math.round(o.v)).padStart(3, "0"); } }, 0.1)
      .to(".ld-bunny", { y: -14, duration: 0.22, ease: "power2.out", yoyo: true, repeat: 1 }, 0.95)
      .to(".ld-ring", { scale: 1.9, opacity: 0, duration: 0.45, ease: "power2.in" }, 1.2)
      .to(".ld-bunny", { scale: 1, duration: 0.8, ease: "expo.inOut" }, 1.3)
      .to(word, { width: wordW, marginLeft: gapW, duration: 0.85, ease: "expo.inOut" }, 1.3)
      .from(".ld-tag > *", { y: 14, opacity: 0, duration: 0.5, ease: "power3.out", stagger: 0.05 }, 1.6)
      .to(".ld-tag, .ld-pct", { opacity: 0, y: -10, duration: 0.35, ease: "power2.in" }, 2.25)
      .add(fly, 2.3)
      .to(".ld-black", { clipPath: "inset(100% 0% 0% 0%)", duration: 0.9, ease: "expo.inOut" }, 2.35)
      .to(".ld-orange", { clipPath: "inset(100% 0% 0% 0%)", duration: 0.95, ease: "expo.inOut" }, 2.45)
      .add(finish, 3.3);
  } else {
    html.classList.remove("is-loading");
    try { sessionStorage.setItem("cbv", "1"); } catch (e) {}
    if ($(".hero")) intro();
  }

  /* ---------------------------------------------------------------- page transitions */
  (function () {
    var pt = $(".pt"); if (!pt) return;
    var label = $(".pt-label", pt), seen = {};
    var NAMES = { "": "Home", work: "Work", services: "Services", industries: "Industries", templates: "Templates", blog: "Blog", about: "About", contact: "Contact", "free-website-preview": "Free preview", privacy: "Privacy" };
    function arrive() {
      if (!html.classList.contains("pt-in")) return;
      setTimeout(function () {
        html.classList.add("pt-reveal");
        setTimeout(function () { html.classList.remove("pt-in", "pt-reveal"); }, 1500);
      }, 420);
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
      setTimeout(function () { location.href = u.href; }, 1150);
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
    var cs = getComputedStyle(html);
    function v3(name, fb) { var a = (cs.getPropertyValue(name) || "").split(",").map(parseFloat); return a.length === 3 && !a.some(isNaN) ? a : fb; }
    gl.uniform3fv(gl.getUniformLocation(pr, "cI"), v3("--gl-base", [0.043, 0.086, 0.157]));
    gl.uniform3fv(gl.getUniformLocation(pr, "cO"), v3("--gl-a", [0.79, 0.62, 0.33]));
    gl.uniform3fv(gl.getUniformLocation(pr, "cH"), v3("--gl-b", [0.95, 0.86, 0.64]));
    var mx = 0.72, my = 0.62, tx = mx, ty = my, vis = true, t0 = performance.now();
    function size() { var s = Math.min(devicePixelRatio || 1, 1.5) * 0.5; c.width = c.clientWidth * s; c.height = c.clientHeight * s; gl.viewport(0, 0, c.width, c.height); }
    size(); w.addEventListener("resize", size);
    c.parentElement.addEventListener("mousemove", function (e) { var r = c.getBoundingClientRect(); tx = (e.clientX - r.left) / r.width; ty = 1 - (e.clientY - r.top) / r.height; });
    new IntersectionObserver(function (es) { vis = es[0].isIntersecting; if (vis) loop(); }).observe(c);
    function loop() {
      if (!vis) return;
      mx += (tx - mx) * 0.04; my += (ty - my) * 0.04;
      gl.uniform2f(uR, c.width, c.height); gl.uniform1f(uT, (performance.now() - t0) / 1000); gl.uniform2f(uM, mx, my);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      requestAnimationFrame(loop);
    }
    loop(); c.classList.add("on");
  })();

  /* ---------------------------------------------------------------- GSAP scroll effects */
  if (fx) {
    // split-line heading reveals
    if (Split) {
      $$(".h2, .phero .h1, .cta .h1, .chat-quote").forEach(function (el) {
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
      var chars = $$(".fb-word i", fb), bun = $(".foot-bunny", fb);
      G.set(chars, { yPercent: 105, rotate: 6, opacity: 0 });
      G.set(bun, { scale: 0, rotate: -30, transformOrigin: "50% 100%" });
      G.timeline({ scrollTrigger: { trigger: fb, start: "top bottom", end: "bottom bottom", scrub: 0.8 } })
        .to(chars, { yPercent: 0, rotate: 0, opacity: 1, ease: "power3.out", stagger: 0.07, duration: 0.6 });
      ST.create({ trigger: fb, start: "bottom bottom+=10", once: true, onEnter: function () {
        G.timeline()
          .to(bun, { scale: 1, rotate: 0, duration: 0.7, ease: "back.out(2.4)" })
          .to(bun, { y: "-0.35em", duration: 0.22, ease: "power2.out", yoyo: true, repeat: 3 }, "+=0.05");
      } });
      fb.addEventListener("mouseenter", function () { G.fromTo(bun, { y: 0 }, { y: "-0.4em", duration: 0.2, ease: "power2.out", yoyo: true, repeat: 1 }); });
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
  $$(".cta-bunny, .brand .bunny").forEach(function (b) {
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
    function setMode() { var v = $('input[name="request"]:checked', form); form.setAttribute("data-mode", v && v.value.indexOf("preview") > -1 ? "preview" : "project"); }
    modeInputs.forEach(function (r) { r.addEventListener("change", setMode); });
    var site = params.get("site"), interest = params.get("interest"), svc = $('[name="service"]', form), msg = $('[name="message"]', form);
    if (site && modeInputs[1]) { modeInputs[1].checked = true; if (svc) svc.value = "Buy a ready-made site"; if (msg && !msg.value) msg.value = "Hi! I'm interested in buying " + site + ". "; }
    if ((interest === "build" || interest === "audit") && modeInputs[1]) { modeInputs[1].checked = true; if (interest === "audit" && svc) svc.value = "Free website & SEO audit"; }
    if (interest === "preview" && modeInputs[0]) modeInputs[0].checked = true;
    var src = $('[name="source"]', form); if (src) src.value = location.pathname;
    setMode();
    var status = $(".form-status", form), btn = $('button[type="submit"]', form);
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      if ($('[name="_honey"]', form).value) return;
      var data = Object.fromEntries(new FormData(form));
      data._subject = (form.getAttribute("data-mode") === "preview" ? "🐇 Free preview request — " : "🐇 New project enquiry — ") + (data.business || data.name || "");
      data._template = "table"; data._captcha = "false"; data.page = location.href;
      var label = btn.innerHTML; btn.disabled = true; btn.innerHTML = "Sending…";
      status.className = "form-status"; status.textContent = "";
      fetch(form.getAttribute("action"), { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(data) })
        .then(function (r) { return r.ok ? r.json() : Promise.reject(r); })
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
          status.innerHTML = 'Something went wrong sending that. Please email <a href="mailto:bhavansh@codebunny.net">bhavansh@codebunny.net</a> or message us on WhatsApp.';
        })
        .finally(function () { btn.disabled = false; btn.innerHTML = label; });
    });
  });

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
  if (w.console && console.log) console.log("%c🐇 Code Bunny", "font:600 20px Georgia;color:#c99e54", "\nLike what you see? Let's build yours → https://www.codebunny.net/free-website-preview/");
})();
