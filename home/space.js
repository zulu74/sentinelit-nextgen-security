/* Starfield, wireframe globe and card tilt. No libraries, no network requests.
   Respects prefers-reduced-motion: everything is drawn once and nothing moves. */
(function () {
  "use strict";
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var dpr = Math.min(window.devicePixelRatio || 1, 2);

  /* ---------- starfield ---------- */
  var sc = document.getElementById("stars");
  var sx = sc && sc.getContext("2d");
  var stars = [];
  var W = 0, H = 0;

  function sizeStars() {
    W = window.innerWidth;
    H = window.innerHeight;
    sc.width = Math.round(W * dpr);
    sc.height = Math.round(H * dpr);
    sx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var n = Math.min(260, Math.round((W * H) / 9000));
    stars = [];
    for (var i = 0; i < n; i++) {
      stars.push({ x: Math.random() * W, y: Math.random() * H, z: 0.2 + Math.random() * 0.8, t: Math.random() * 6.28 });
    }
  }

  function drawStars(t) {
    sx.clearRect(0, 0, W, H);
    for (var i = 0; i < stars.length; i++) {
      var s = stars[i];
      if (!reduce) {
        s.y += 0.035 * s.z;
        if (s.y > H) { s.y = 0; s.x = Math.random() * W; }
      }
      var tw = reduce ? 1 : 0.65 + 0.35 * Math.sin(t / 900 + s.t);
      sx.fillStyle = "rgba(220,232,255," + (0.25 + 0.7 * s.z * tw).toFixed(3) + ")";
      var r = 0.5 + s.z * 1.0;
      sx.fillRect(s.x, s.y, r, r);
    }
  }

  /* ---------- wireframe globe with an orbit ring ---------- */
  var gc = document.getElementById("globe");
  var gx = gc && gc.getContext("2d");
  var gw = 0;
  var TILT = 0.42;

  function sizeGlobe() {
    var r = gc.getBoundingClientRect();
    gw = Math.max(1, Math.round(r.width));
    gc.width = Math.round(gw * dpr);
    gc.height = Math.round(gw * dpr);
    gx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function tiltX(p) {
    var c = Math.cos(TILT), s = Math.sin(TILT);
    return { x: p.x, y: p.y * c - p.z * s, z: p.y * s + p.z * c };
  }

  function sphere(R, lat, lon, spin) {
    var cl = Math.cos(lat);
    return tiltX({ x: R * cl * Math.sin(lon + spin), y: R * Math.sin(lat), z: R * cl * Math.cos(lon + spin) });
  }

  function ring(R, th) {
    var x = R * Math.cos(th), z = R * Math.sin(th), a = 0.5;
    return tiltX({ x: x * Math.cos(a), y: x * Math.sin(a), z: z });
  }

  function seg(p, q, R, base, span, width) {
    var depth = ((p.z + q.z) / 2 / R + 1) / 2;
    gx.strokeStyle = "rgba(141,188,255," + (base + span * depth).toFixed(3) + ")";
    gx.lineWidth = width;
    gx.beginPath();
    gx.moveTo(gw / 2 + p.x, gw / 2 - p.y);
    gx.lineTo(gw / 2 + q.x, gw / 2 - q.y);
    gx.stroke();
  }

  function drawGlobe(angle) {
    gx.clearRect(0, 0, gw, gw);
    var R = gw * 0.3, i, j, p, q;
    var D = Math.PI / 180;
    for (i = -60; i <= 60; i += 30) {                    /* parallels */
      for (j = 0; j < 360; j += 6) {
        p = sphere(R, i * D, j * D, angle);
        q = sphere(R, i * D, (j + 6) * D, angle);
        seg(p, q, R, 0.05, 0.5, 1);
      }
    }
    for (i = 0; i < 360; i += 30) {                      /* meridians */
      for (j = -90; j < 90; j += 6) {
        p = sphere(R, j * D, i * D, angle);
        q = sphere(R, (j + 6) * D, i * D, angle);
        seg(p, q, R, 0.05, 0.5, 1);
      }
    }
    var RR = R * 1.38;                                   /* orbit ring */
    for (j = 0; j < 360; j += 4) {
      p = ring(RR, j * D);
      q = ring(RR, (j + 4) * D);
      seg(p, q, RR, 0.04, 0.35, 1);
    }
    var sat = ring(RR, angle * 1.7 + 1.2);               /* satellite */
    var depth = (sat.z / RR + 1) / 2;
    gx.fillStyle = "rgba(234,240,247," + (0.55 + 0.45 * depth).toFixed(3) + ")";
    gx.beginPath();
    gx.arc(gw / 2 + sat.x, gw / 2 - sat.y, 2.6, 0, 6.2832);
    gx.fill();
  }

  /* ---------- card tilt (mouse only) ---------- */
  function setupTilt() {
    if (reduce || !window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;
    var cards = document.querySelectorAll(".card");
    Array.prototype.forEach.call(cards, function (c) {
      c.addEventListener("pointermove", function (e) {
        var b = c.getBoundingClientRect();
        var px = (e.clientX - b.left) / b.width, py = (e.clientY - b.top) / b.height;
        c.style.setProperty("--ry", ((px - 0.5) * 7).toFixed(2) + "deg");
        c.style.setProperty("--rx", ((0.5 - py) * 7).toFixed(2) + "deg");
        c.style.setProperty("--mx", (px * 100).toFixed(1) + "%");
        c.style.setProperty("--my", (py * 100).toFixed(1) + "%");
      });
      c.addEventListener("pointerleave", function () {
        c.style.setProperty("--rx", "0deg");
        c.style.setProperty("--ry", "0deg");
      });
    });
  }

  /* ---------- run ---------- */
  var angle = 0.8, last = 0, frame = 0;

  function paintAll(t) {
    if (sx) drawStars(t);
    if (gx) drawGlobe(angle);
  }

  function loop(t) {
    var dt = last ? Math.min(t - last, 64) : 16;
    last = t;
    angle += dt * 0.00018;
    frame++;
    if (sx) drawStars(t);
    if (gx && frame % 2 === 0) drawGlobe(angle);
    window.requestAnimationFrame(loop);
  }

  function resize() {
    if (sc) sizeStars();
    if (gc) sizeGlobe();
    paintAll(0);
  }

  var timer = 0;
  window.addEventListener("resize", function () {
    window.clearTimeout(timer);
    timer = window.setTimeout(resize, 150);
  });

  resize();
  setupTilt();
  if (!reduce) window.requestAnimationFrame(loop);
})();
