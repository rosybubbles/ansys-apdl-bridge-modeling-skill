/* APDL Bridge Atlas - application logic (graph, templates, evidence, guide) */
(function () {
  "use strict";

  var KG = window.ATLAS_KG;
  var I18N = window.I18N;
  var nodes = KG.nodes;
  var edges = KG.edges;
  var meta = KG.meta;
  var groups = meta.groups;
  var groupKeys = Object.keys(groups);
  var nodeById = {};
  nodes.forEach(function (n) { nodeById[n.id] = n; });

  var lang = localStorage.getItem("atlas.lang") || "en";
  var urlLang = (new URLSearchParams(location.search)).get("lang");
  if (urlLang && I18N[urlLang]) { lang = urlLang; localStorage.setItem("atlas.lang", lang); }
  if (!I18N[lang]) lang = "en";

  function t(key) {
    var d = I18N[lang] || I18N.en;
    return d[key] != null ? d[key] : (I18N.en[key] != null ? I18N.en[key] : key);
  }
  function tx(obj) {
    if (!obj) return "";
    if (typeof obj === "string") return obj;
    return obj[lang] || obj.en || obj.zh || "";
  }
  function fmt(n) { return Number(n).toLocaleString("en-US"); }
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function colorOf(node) {
    var g = groups[node.group] || groups.domain;
    return g.color;
  }
  function groupName(g) { return groups[g] ? tx(groups[g]) : g; }

  /* adjacency */
  var outMap = {}, inMap = {};
  nodes.forEach(function (n) { outMap[n.id] = []; inMap[n.id] = []; });
  edges.forEach(function (e) {
    if (outMap[e.source]) outMap[e.source].push(e);
    if (inMap[e.target]) inMap[e.target].push(e);
  });
  function neighborsOf(id) {
    var s = {};
    (outMap[id] || []).forEach(function (e) { s[e.target] = true; });
    (inMap[id] || []).forEach(function (e) { s[e.source] = true; });
    return s;
  }

  /* ------------------------------------------------------------------ state */
  var state = {
    selected: null,
    hovered: null,
    query: "",
    activeGroups: {},
    labelMode: 0, /* 0 key, 1 all, 2 off */
    spin: true,
    view: "graph"
  };
  groupKeys.forEach(function (g) { state.activeGroups[g] = true; });

  /* ------------------------------------------------------------- toast */
  var toastTimer = null;
  function toast(msg) {
    var el = document.getElementById("toast");
    el.textContent = msg;
    el.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.classList.remove("show"); }, 1800);
  }

  /* --------------------------------------------------------- external links */
  function openExternal(url) {
    if (!url) return;
    if (window.atlasAPI && window.atlasAPI.openExternal) {
      window.atlasAPI.openExternal(url);
    } else {
      window.open(url, "_blank", "noopener");
    }
  }
  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(function () { toast(t("detail.copied")); }, function () {});
    }
  }

  /* =================================================================== 3D */
  var renderer, scene, camera, controls, raycaster, pointer;
  var nodeObjects = {}, edgeLines, highlightLines, halo;
  var labelEls = {};
  var stageEl = document.getElementById("stage");
  var canvasEl = document.getElementById("gl");
  var labelLayer = document.getElementById("labels");
  var tooltipEl = document.getElementById("tooltip");
  var camTween = null;
  var BASE_DIST = 150;

  function makeGlowTexture() {
    var c = document.createElement("canvas");
    c.width = c.height = 128;
    var g = c.getContext("2d");
    var grd = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    grd.addColorStop(0, "rgba(255,255,255,1)");
    grd.addColorStop(0.16, "rgba(255,255,255,0.96)");
    grd.addColorStop(0.3, "rgba(220,235,255,0.55)");
    grd.addColorStop(0.52, "rgba(160,190,255,0.18)");
    grd.addColorStop(1, "rgba(0,0,0,0)");
    g.fillStyle = grd;
    g.fillRect(0, 0, 128, 128);
    var tex = new THREE.CanvasTexture(c);
    tex.needsUpdate = true;
    return tex;
  }
  function makeRingTexture() {
    var c = document.createElement("canvas");
    c.width = c.height = 128;
    var g = c.getContext("2d");
    g.strokeStyle = "rgba(125,211,252,1)";
    g.lineWidth = 5;
    g.beginPath();
    g.arc(64, 64, 46, 0, Math.PI * 2);
    g.stroke();
    g.strokeStyle = "rgba(125,211,252,0.35)";
    g.lineWidth = 10;
    g.beginPath();
    g.arc(64, 64, 46, 0, Math.PI * 2);
    g.stroke();
    return new THREE.CanvasTexture(c);
  }

  var NODE_SIZE = {
    template: 9.5, pitfall: 7.6, typology: 8.2, domain: 7.0, element: 7.0,
    analysis: 6.8, section: 6.0, material: 6.0, component: 6.4, evidence: 6.6, reference: 5.2
  };

  function initThree() {
    renderer = new THREE.WebGLRenderer({ canvas: canvasEl, antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(52, 1, 0.5, 4000);
    camera.position.set(0, 34, BASE_DIST);

    controls = new THREE.OrbitControls(camera, canvasEl);
    controls.enableDamping = true;
    controls.dampingFactor = 0.07;
    controls.rotateSpeed = 0.55;
    controls.zoomSpeed = 0.8;
    controls.panSpeed = 0.7;
    controls.minDistance = 16;
    controls.maxDistance = 520;
    controls.autoRotate = state.spin;
    controls.autoRotateSpeed = 0.45;
    controls.target.set(0, 0, 0);

    raycaster = new THREE.Raycaster();
    pointer = new THREE.Vector2();

    var glowTex = makeGlowTexture();
    var ringTex = makeRingTexture();

    nodes.forEach(function (n) {
      var col = new THREE.Color(colorOf(n));
      var mat = new THREE.SpriteMaterial({
        map: glowTex, color: col, transparent: true, opacity: 0.95,
        depthWrite: false, blending: THREE.AdditiveBlending
      });
      var sp = new THREE.Sprite(mat);
      var s = NODE_SIZE[n.type] || 6;
      sp.scale.set(s, s, 1);
      sp.position.set(n.pos[0], n.pos[1], n.pos[2]);
      sp.userData.id = n.id;
      scene.add(sp);
      nodeObjects[n.id] = sp;

      var el = document.createElement("div");
      el.className = "lbl";
      el.textContent = tx(n.label);
      el.style.display = "none";
      labelLayer.appendChild(el);
      labelEls[n.id] = el;
    });

    halo = new THREE.Sprite(new THREE.SpriteMaterial({
      map: ringTex, color: 0x7dd3fc, transparent: true, opacity: 0.95,
      depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending
    }));
    halo.scale.set(16, 16, 1);
    halo.visible = false;
    scene.add(halo);

    var edgeMat = new THREE.LineBasicMaterial({
      vertexColors: true, transparent: true, opacity: 0.30,
      depthWrite: false, blending: THREE.AdditiveBlending
    });
    edgeLines = new THREE.LineSegments(new THREE.BufferGeometry(), edgeMat);
    scene.add(edgeLines);
    rebuildEdges();

    highlightLines = new THREE.LineSegments(
      new THREE.BufferGeometry(),
      new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, opacity: 0.95, depthWrite: false, blending: THREE.AdditiveBlending })
    );
    scene.add(highlightLines);

    resize();
    if (window.ResizeObserver) {
      new ResizeObserver(resize).observe(stageEl);
    } else {
      window.addEventListener("resize", resize);
    }
    bindPointer();
    animate();
  }

  function resize() {
    if (!renderer) return;
    var w = stageEl.clientWidth, h = stageEl.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
  }

  function rebuildEdges() {
    var pos = [], col = [];
    edges.forEach(function (e) {
      var a = nodeById[e.source], b = nodeById[e.target];
      if (!a || !b) return;
      if (!state.activeGroups[a.group] || !state.activeGroups[b.group]) return;
      pos.push(a.pos[0], a.pos[1], a.pos[2], b.pos[0], b.pos[1], b.pos[2]);
      var ca = new THREE.Color(colorOf(a)), cb = new THREE.Color(colorOf(b));
      col.push(ca.r * 0.9, ca.g * 0.9, ca.b * 0.9, cb.r * 0.9, cb.g * 0.9, cb.b * 0.9);
    });
    edgeLines.geometry.dispose();
    var g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    edgeLines.geometry = g;
  }

  function rebuildHighlight() {
    var id = state.selected;
    if (!id) {
      highlightLines.geometry.dispose();
      highlightLines.geometry = new THREE.BufferGeometry();
      return;
    }
    var sel = nodeById[id];
    var pos = [], col = [];
    var sc = new THREE.Color(colorOf(sel));
    function push(e, otherId) {
      var o = nodeById[otherId];
      if (!o || !state.activeGroups[o.group]) return;
      var oc = new THREE.Color(colorOf(o));
      pos.push(sel.pos[0], sel.pos[1], sel.pos[2], o.pos[0], o.pos[1], o.pos[2]);
      col.push(sc.r, sc.g, sc.b, oc.r, oc.g, oc.b);
    }
    (outMap[id] || []).forEach(function (e) { push(e, e.target); });
    (inMap[id] || []).forEach(function (e) { push(e, e.source); });
    highlightLines.geometry.dispose();
    var g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    highlightLines.geometry = g;
  }

  function applyVisibility() {
    var nbrs = state.selected ? neighborsOf(state.selected) : null;
    nodes.forEach(function (n) {
      var sp = nodeObjects[n.id];
      var visible = !!state.activeGroups[n.group];
      sp.visible = visible;
      if (!visible) return;
      if (state.selected && n.id !== state.selected && !nbrs[n.id]) {
        sp.material.opacity = 0.20;
      } else if (state.hovered === n.id) {
        sp.material.opacity = 1.0;
      } else {
        sp.material.opacity = 0.95;
      }
    });
    if (state.selected && nodeById[state.selected]) {
      halo.visible = true;
      var p = nodeById[state.selected].pos;
      halo.position.set(p[0], p[1], p[2]);
    } else {
      halo.visible = false;
    }
    rebuildEdges();
    rebuildHighlight();
    updateLabelsText();
  }

  function updateLabelsText() {
    nodes.forEach(function (n) {
      labelEls[n.id].textContent = tx(n.label);
    });
  }

  var v3 = null;
  function updateLabels() {
    if (!v3) v3 = new THREE.Vector3();
    var w = stageEl.clientWidth, h = stageEl.clientHeight;
    var nbrs = state.selected ? neighborsOf(state.selected) : null;
    var mode = state.labelMode;
    nodes.forEach(function (n) {
      var el = labelEls[n.id];
      var sp = nodeObjects[n.id];
      var show = sp.visible && (n.id === state.selected || n.id === state.hovered ||
        (mode === 0 && nbrs && nbrs[n.id]) ||
        (mode === 1 && (nbrs ? (nbrs[n.id] || n.type === "template" || n.type === "typology") : true)));
      if (!show) { if (el.style.display !== "none") el.style.display = "none"; return; }
      v3.set(sp.position.x, sp.position.y, sp.position.z).project(camera);
      if (v3.z > 1 || v3.z < -1) { el.style.display = "none"; return; }
      var x = (v3.x * 0.5 + 0.5) * w;
      var y = (-v3.y * 0.5 + 0.5) * h;
      el.style.display = "block";
      el.style.transform = "translate(" + x.toFixed(1) + "px," + (y - 9).toFixed(1) + "px) translate(-50%,-100%)";
      el.className = "lbl" + (n.id === state.selected ? " sel" : (n.type === "template" || n.type === "typology" ? " key" : "")) + (nbrs && !nbrs[n.id] && n.id !== state.selected ? " dim" : "");
    });
  }

  function animate() {
    requestAnimationFrame(animate);
    if (!renderer) return;
    if (camTween) {
      var now = performance.now();
      var k = Math.min(1, (now - camTween.t0) / camTween.dur);
      var e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      camera.position.lerpVectors(camTween.fromPos, camTween.toPos, e);
      controls.target.lerpVectors(camTween.fromTarget, camTween.toTarget, e);
      if (k >= 1) camTween = null;
    }
    controls.autoRotate = state.spin && !camTween;
    controls.update();
    if (state.selected) {
      var pulse = 1 + 0.08 * Math.sin(performance.now() * 0.005);
      var base = (NODE_SIZE[nodeById[state.selected].type] || 6) * 1.85;
      halo.scale.set(base * pulse, base * pulse, 1);
    }
    renderer.render(scene, camera);
    updateLabels();
  }

  function focusNode(id, dist) {
    var n = nodeById[id];
    if (!n) return;
    var target = new THREE.Vector3(n.pos[0], n.pos[1], n.pos[2]);
    var dir = new THREE.Vector3().subVectors(camera.position, controls.target);
    if (dir.lengthSq() < 1e-6) dir.set(0, 0.25, 1);
    dir.normalize();
    var d = dist || 62;
    camTween = {
      t0: performance.now(), dur: 700,
      fromPos: camera.position.clone(),
      toPos: target.clone().add(dir.multiplyScalar(d)),
      fromTarget: controls.target.clone(),
      toTarget: target
    };
  }

  function bindPointer() {
    var down = null, moved = false;
    canvasEl.addEventListener("pointerdown", function (e) { down = { x: e.clientX, y: e.clientY }; moved = false; });
    canvasEl.addEventListener("pointermove", function (e) {
      var r = canvasEl.getBoundingClientRect();
      pointer.x = ((e.clientX - r.left) / r.width) * 2 - 1;
      pointer.y = -((e.clientY - r.top) / r.height) * 2 + 1;
      if (down && Math.hypot(e.clientX - down.x, e.clientY - down.y) > 5) moved = true;
      var hit = pick();
      if (hit !== state.hovered) {
        state.hovered = hit;
        if (hit) {
          var n = nodeById[hit];
          tooltipEl.innerHTML = "<b>" + esc(tx(n.label)) + "</b><span>" + esc(tx(n.summary)) + "</span><em>" + esc(groupName(n.group)) + "</em>";
          tooltipEl.style.left = (e.clientX - r.left) + "px";
          tooltipEl.style.top = (e.clientY - r.top) + "px";
          tooltipEl.classList.add("show");
          canvasEl.style.cursor = "pointer";
        } else {
          tooltipEl.classList.remove("show");
          canvasEl.style.cursor = "grab";
        }
        applyVisibility();
      } else if (hit) {
        tooltipEl.style.left = (e.clientX - r.left) + "px";
        tooltipEl.style.top = (e.clientY - r.top) + "px";
      }
    });
    canvasEl.addEventListener("pointerup", function (e) {
      if (down && !moved) {
        var hit = pick();
        if (hit) selectNode(hit, false);
      }
      down = null;
    });
    canvasEl.addEventListener("pointerleave", function () {
      if (state.hovered) { state.hovered = null; tooltipEl.classList.remove("show"); applyVisibility(); }
    });
    canvasEl.addEventListener("dblclick", function () {
      if (state.selected) focusNode(state.selected, 48);
    });
  }

  function pick() {
    raycaster.setFromCamera(pointer, camera);
    var list = [];
    nodes.forEach(function (n) { if (nodeObjects[n.id].visible) list.push(nodeObjects[n.id]); });
    var hits = raycaster.intersectObjects(list, false);
    return hits.length ? hits[0].object.userData.id : null;
  }

  /* ================================================================ selection */
  function selectNode(id, focus) {
    if (!nodeById[id]) return;
    state.selected = id;
    applyVisibility();
    renderDetail(nodeById[id]);
    renderNodeList();
    if (focus) focusNode(id, 82);
  }
  function clearSelection() {
    state.selected = null;
    applyVisibility();
    renderDetail(null);
    renderNodeList();
  }

  /* =============================================================== detail panel */
  var detailEmpty = document.getElementById("detailEmpty");
  var detailBody = document.getElementById("detailBody");
  var expanded = {};

  function resultsLabel(key) {
    var map = {
      midspan_uy_mm: { en: "Midspan UY (mm)", zh: "跨中 UY (mm)" },
      midspan_uy_m: { en: "Midspan UY (m)", zh: "跨中 UY (m)" },
      quarter_uy_mm: { en: "Quarter-point UY (mm)", zh: "四分点 UY (mm)" },
      quarter_uy_m: { en: "Quarter-point UY (m)", zh: "四分点 UY (m)" },
      apex_uy_mm: { en: "Apex UY (mm)", zh: "拱顶 UY (mm)" },
      volume_m3: { en: "Volume (m3)", zh: "体积 (m3)" },
      total_reaction_N: { en: "Total reaction (N)", zh: "总反力 (N)" },
      freq_hz: { en: "Frequencies (Hz)", zh: "频率 (Hz)" },
      deck_uy_mm: { en: "Deck UY (mm)", zh: "桥面 UY (mm)" },
      tower_top_ux_mm: { en: "Tower-top UX (mm)", zh: "塔顶 UX (mm)" },
      tower_top_ux_m: { en: "Tower-top UX (m)", zh: "塔顶 UX (m)" },
      cable_force_kN: { en: "Cable force (kN)", zh: "索力 (kN)" },
      bearing_uy_mm: { en: "Bearing settlement (mm)", zh: "支座沉降 (mm)" },
      buckling_factor: { en: "Buckling factor", zh: "屈曲因子" },
      euler_estimate: { en: "Euler estimate", zh: "Euler 估算" },
      peak_defl_m: { en: "Peak deflection (m)", zh: "峰值挠度 (m)" },
      euler_defl_m: { en: "Euler-Bernoulli (m)", zh: "Euler-Bernoulli 解 (m)" },
      error_percent: { en: "Difference (%)", zh: "误差 (%)" },
      csv_lines: { en: "CSV lines", zh: "CSV 行数" }
    };
    if (map[key]) return tx(map[key]);
    return key.replace(/_/g, " ");
  }

  function renderDetail(node) {
    if (!node) {
      detailEmpty.hidden = false;
      detailBody.hidden = true;
      renderQuickStart();
      return;
    }
    detailEmpty.hidden = true;
    detailBody.hidden = false;
    expanded = {};

    var html = "";
    var gcol = colorOf(node);
    html += '<div class="d-head"><span class="d-type"><i style="background:' + gcol + ';box-shadow:0 0 10px ' + gcol + '"></i>' + esc(groupName(node.group)) + '</span>' +
      '<button class="d-close" data-act="close" title="Close">×</button></div>';
    html += '<h2 class="d-title">' + esc(tx(node.label)) + "</h2>";
    html += '<p class="d-sub">' + esc(tx(node.summary)) + "</p>";

    var chips = [];
    if (node.type === "template") chips.push('<span class="d-chip verified">✓ ' + esc(t("detail.verified")) + "</span>");
    (node.analysis_types || []).forEach(function (a) { chips.push('<span class="d-chip">' + esc(a) + "</span>"); });
    if (node.guard) chips.push('<span class="d-chip warn">' + esc(t("detail.guard")) + ": " + esc(node.guard) + "</span>");
    (node.tags || []).forEach(function (tg) { chips.push('<span class="d-chip">#' + esc(tg) + "</span>"); });
    if (chips.length) html += '<div class="d-chiprow">' + chips.join("") + "</div>";

    html += '<div class="d-sec"><h4>' + esc(t("detail.detail")) + '</h4><p class="d-text">' + esc(tx(node.detail)) + "</p></div>";

    if (node.type === "pitfall") {
      html += '<div class="d-sec"><h4>' + esc(t("detail.symptom")) + '</h4><div class="d-pit sym"><p>' + esc(tx(node.symptom)) + "</p></div></div>";
      html += '<div class="d-sec"><h4>' + esc(t("detail.fix")) + '</h4><div class="d-pit fix"><p>' + esc(tx(node.fix)) + "</p></div></div>";
    }

    if (node.type === "template") {
      html += '<div class="d-sec"><h4>' + esc(t("detail.results")) + '</h4><div class="d-results">';
      Object.keys(node.results || {}).forEach(function (k) {
        var v = node.results[k];
        var val = Array.isArray(v) ? v.map(function (x) { return typeof x === "number" ? (Math.abs(x) < 1 ? x : x.toLocaleString("en-US")) : x; }).join(" / ") : (typeof v === "number" ? v.toLocaleString("en-US") : v);
        html += '<div class="d-res"><span>' + esc(resultsLabel(k)) + "</span><b>" + esc(val) + "</b></div>";
      });
      html += "</div>";
      html += '<div class="d-file"><code>' + esc(node.file) + '</code><button data-act="copy" data-text="' + esc(node.file) + '">' + esc(t("detail.copy")) + "</button></div>";
      html += '<div class="d-kv" style="margin-top:10px"><dt>' + esc(t("detail.release")) + "</dt><dd>ANSYS " + esc(node.ansys_release) + "</dd></div>";
      html += "</div>";
    }

    /* connections */
    var outs = outMap[node.id] || [], ins = inMap[node.id] || [];
    html += '<div class="d-sec"><h4>' + esc(t("detail.related")) + " · " + (outs.length + ins.length) + "</h4>";
    html += renderLinks("out", outs.map(function (e) { return { id: e.target, type: e.type }; }));
    html += renderLinks("in", ins.map(function (e) { return { id: e.source, type: e.type }; }));
    html += "</div>";

    /* related bibliography */
    html += '<div class="d-sec"><h4>' + esc(t("detail.sources")) + '</h4><div class="d-src" id="dSrc"><div class="d-text" style="color:var(--text-2);font-size:12.5px">' + esc(t("toast.loading")) + "</div></div>";
    html += '<div style="margin-top:8px"><button class="d-more" data-act="evidence" data-q="' + esc(node.label.en) + '">' + esc(t("detail.openEvidence")) + " →</button></div></div>";

    /* refs */
    if (node.refs && node.refs.length) {
      html += '<div class="d-sec"><h4>' + esc(t("detail.refs")) + "</h4>";
      node.refs.forEach(function (r) {
        var target = nodeById[r];
        if (target) html += '<button class="d-ref" data-act="goto" data-id="' + esc(r) + '" style="border:0;background:transparent;text-align:left;width:100%;cursor:pointer">' + esc(r) + "</button>";
        else html += '<div class="d-ref">' + esc(r) + "</div>";
      });
      html += "</div>";
    }

    detailBody.innerHTML = html;
    detailBody.scrollTop = 0;

    /* load bibliography lazily */
    if (node.sources && node.sources.length) {
      ensureSources(function () {
        var list = document.getElementById("dSrc");
        if (!list) return;
        var byUid = sourcesIndex();
        var items = node.sources.map(function (u) { return byUid[u]; }).filter(Boolean);
        if (!items.length) { list.innerHTML = '<div class="d-text" style="font-size:12.5px">' + esc(t("detail.noSources")) + "</div>"; return; }
        list.innerHTML = items.map(function (s) {
          var url = s.oa_url || s.landing_url || (s.doi ? "https://doi.org/" + s.doi : "");
          var meta = [s.year || "", s.venue || ""].filter(Boolean).join(" · ");
          return '<a href="#" data-act="ext" data-url="' + esc(url) + '"><span class="t">' + esc(s.title) + '</span><span class="m">' + esc(meta) + "</span></a>";
        }).join("");
      });
    } else {
      var el = document.getElementById("dSrc");
      if (el) el.innerHTML = '<div class="d-text" style="font-size:12.5px;color:var(--text-2)">' + esc(t("detail.noSources")) + "</div>";
    }
  }

  function renderLinks(dir, list) {
    if (!list.length) return "";
    var key = (state.selected || "") + ":" + dir;
    var limit = expanded[key] ? 999 : 10;
    var shown = list.slice(0, limit);
    var h = '<div class="d-links">';
    shown.forEach(function (item) {
      var n = nodeById[item.id];
      if (!n) return;
      var rel = meta.edge_types[item.type] ? tx(meta.edge_types[item.type]) : item.type;
      h += '<button class="d-link" data-act="goto" data-id="' + esc(n.id) + '"><i style="background:' + colorOf(n) + '"></i><span>' + esc(tx(n.label)) + '</span><span class="rel">' + (dir === "out" ? "" : "← ") + esc(rel) + "</span></button>";
    });
    h += "</div>";
    if (list.length > limit) h += '<button class="d-more" data-act="more" data-key="' + esc(key) + '">' + esc(t("detail.showAll")) + " (" + list.length + ")</button>";
    return h;
  }

  function renderQuickStart() {
    var box = document.getElementById("quickStart");
    if (!box) return;
    var picks = [
      { id: "typ:grillage", label: t("quick.typologies") },
      { id: "pit:loop_index", label: t("quick.pitfalls") },
      { id: "tpl:01", label: t("quick.templates") },
      { id: "el:beam188", label: t("quick.elements") }
    ];
    box.innerHTML = picks.map(function (p) {
      return '<button data-act="goto" data-id="' + p.id + '">' + esc(p.label) + "</button>";
    }).join("");
  }

  /* ============================================================ sidebar lists */
  function renderGroupList() {
    var box = document.getElementById("groupList");
    var counts = {};
    nodes.forEach(function (n) { counts[n.group] = (counts[n.group] || 0) + 1; });
    box.innerHTML = groupKeys.map(function (g) {
      var on = state.activeGroups[g];
      return '<button class="group-item' + (on ? "" : " off") + '" data-act="group" data-g="' + g + '">' +
        '<span class="dot" style="background:' + groups[g].color + ';color:' + groups[g].color + '"></span>' +
        '<span class="name">' + esc(tx(groups[g])) + '</span><span class="num">' + (counts[g] || 0) + "</span></button>";
    }).join("");
  }

  function filteredNodes() {
    var q = state.query.trim().toLowerCase();
    return nodes.filter(function (n) {
      if (!state.activeGroups[n.group]) return false;
      if (!q) return true;
      var hay = [n.label.en, n.label.zh, n.summary.en, n.summary.zh, (n.tags || []).join(" "), n.id, (n.refs || []).join(" ")].join(" ").toLowerCase();
      return hay.indexOf(q) >= 0;
    });
  }

  function renderNodeList() {
    var box = document.getElementById("nodeList");
    var list = filteredNodes();
    var order = { domain: 0, evidence: 1, typology: 2, component: 3, element: 4, section: 5, material: 6, analysis: 7, template: 8, pitfall: 9, reference: 10 };
    list.sort(function (a, b) {
      var oa = order[a.type] != null ? order[a.type] : 20, ob = order[b.type] != null ? order[b.type] : 20;
      if (oa !== ob) return oa - ob;
      return tx(a.label).localeCompare(tx(b.label));
    });
    document.getElementById("resultCount").textContent = list.length;
    box.innerHTML = list.slice(0, 300).map(function (n) {
      return '<button class="node-row' + (state.selected === n.id ? " active" : "") + '" data-act="goto" data-id="' + esc(n.id) + '">' +
        '<span class="dot" style="background:' + colorOf(n) + '"></span><span class="t">' + esc(tx(n.label)) + "</span>" +
        (n.type === "template" ? '<span class="badge">✓</span>' : "") + "</button>";
    }).join("");
  }

  function renderLegend() {
    var box = document.getElementById("legend");
    box.innerHTML = groupKeys.filter(function (g) { return state.activeGroups[g]; }).map(function (g) {
      return '<span><i style="background:' + groups[g].color + ';box-shadow:0 0 8px ' + groups[g].color + '"></i>' + esc(tx(groups[g])) + "</span>";
    }).join("");
  }

  /* ================================================================== tabs */
  function switchView(view) {
    state.view = view;
    document.querySelectorAll(".tab").forEach(function (b) { b.classList.toggle("active", b.dataset.view === view); });
    ["graph", "templates", "evidence", "guide"].forEach(function (v) {
      var el = document.getElementById("view" + v.charAt(0).toUpperCase() + v.slice(1));
      if (el) el.classList.toggle("active", v === view);
    });
    if (window.history && window.history.replaceState) {
      window.history.replaceState(null, "", "#" + view);
    }
    if (view === "graph") {
      requestAnimationFrame(function () { resize(); });
    }
    if (view === "evidence") {
      ensureSources(function () { renderEvidence(); });
    }
  }

  /* ============================================================ templates view */
  function renderTemplates() {
    var tpls = nodes.filter(function (n) { return n.type === "template"; }).sort(function (a, b) { return a.id < b.id ? -1 : 1; });
    document.getElementById("tabTplCount").textContent = tpls.length;
    var grid = document.getElementById("tplGrid");
    grid.innerHTML = tpls.map(function (n) {
      var res = Object.keys(n.results || {}).slice(0, 4).map(function (k) {
        var v = n.results[k];
        return "<span>" + esc(resultsLabel(k).replace(/\s*\(.*\)$/, "")) + ": " + esc(Array.isArray(v) ? v.join(" / ") : (typeof v === "number" ? v.toLocaleString("en-US") : v)) + "</span>";
      }).join("");
      return '<div class="tpl-card"><h3>' + esc(tx(n.label)) + "</h3><p>" + esc(tx(n.summary)) + "</p>" +
        '<div class="chips"><span class="d-chip verified">✓ ' + esc(t("tpl.verified")) + "</span>" +
        (n.analysis_types || []).map(function (a) { return '<span class="d-chip">' + esc(a) + "</span>"; }).join("") + "</div>" +
        '<div class="res">' + res + "</div>" +
        '<div class="foot"><code>' + esc(n.file) + '</code><button class="btn ghost" data-act="copy" data-text="' + esc(n.file) + '">' + esc(t("tpl.copy")) + '</button><button class="btn" data-act="goto-graph" data-id="' + esc(n.id) + '">' + esc(t("tpl.open")) + "</button></div></div>";
    }).join("");

    var table = document.getElementById("tplTable");
    var rows = tpls.map(function (n) {
      var res = Object.keys(n.results || {}).map(function (k) {
        var v = n.results[k];
        return resultsLabel(k).replace(/\s*\(.*\)$/, "") + ": " + (Array.isArray(v) ? v.join(" / ") : (typeof v === "number" ? v.toLocaleString("en-US") : v));
      }).join("; ");
      return "<tr><td>" + esc(tx(n.label)) + "</td><td>" + esc((n.analysis_types || []).join(", ")) + '</td><td class="ok">0</td><td class="ok">0</td><td class="ok">✓ ' + esc(t("tpl.verified")) + '</td><td class="mono">' + esc(res) + "</td></tr>";
    }).join("");
    table.innerHTML = "<thead><tr><th>" + esc(t("tpl.col.id")) + "</th><th>" + esc(t("tpl.col.analysis")) + "</th><th>" + esc(t("tpl.col.errors")) + "</th><th>" + esc(t("tpl.col.warnings")) + "</th><th>" + esc(t("tpl.col.status")) + "</th><th>" + esc(t("tpl.col.results")) + "</th></tr></thead><tbody>" + rows + "</tbody>";
  }

  /* ============================================================= evidence view */
  var srcReady = false, sources = null, srcByUid = null;
  var ev = { q: "", type: "", year: "", lang: "", oa: false, page: 1, pageSize: 25 };
  var evBuilt = false;

  function sourcesIndex() {
    if (!srcByUid) {
      srcByUid = {};
      (window.ATLAS_SOURCES || []).forEach(function (s) { srcByUid[s.uid] = s; });
    }
    return srcByUid;
  }
  var srcWaiters = [];
  function ensureSources(cb) {
    if (window.ATLAS_SOURCES) {
      srcReady = true;
      if (cb) cb();
      return;
    }
    if (cb) srcWaiters.push(cb);
    if (srcReady || document.getElementById("srcScript")) return;
    var s = document.createElement("script");
    s.id = "srcScript";
    s.src = "data/sources.js";
    s.onload = function () {
      srcReady = true;
      var q = srcWaiters.slice();
      srcWaiters = [];
      q.forEach(function (fn) { try { fn(); } catch (err) { console.error(err); } });
    };
    document.head.appendChild(s);
  }

  function buildEvFilters() {
    if (evBuilt || !window.ATLAS_SOURCES) return;
    evBuilt = true;
    sources = window.ATLAS_SOURCES;
    var types = {}, years = {}, langs = {};
    sources.forEach(function (s) {
      if (s.type) types[s.type] = (types[s.type] || 0) + 1;
      if (s.year) years[s.year] = (years[s.year] || 0) + 1;
      if (s.language) langs[s.language] = (langs[s.language] || 0) + 1;
    });
    var tSel = document.getElementById("evType");
    tSel.innerHTML = '<option value="">' + esc(t("ev.allTypes")) + "</option>" + Object.keys(types).sort(function (a, b) { return types[b] - types[a]; }).map(function (k) {
      return '<option value="' + esc(k) + '">' + esc(k.replace(/_/g, " ")) + " (" + types[k] + ")</option>";
    }).join("");
    var ySel = document.getElementById("evYear");
    ySel.innerHTML = '<option value="">' + esc(t("ev.allYears")) + "</option>" + Object.keys(years).sort(function (a, b) { return b - a; }).map(function (k) {
      return '<option value="' + esc(k) + '">' + esc(k) + "</option>";
    }).join("");
    var lSel = document.getElementById("evLang");
    lSel.innerHTML = '<option value="">' + esc(t("ev.allLangs")) + "</option>" + Object.keys(langs).sort().map(function (k) {
      return '<option value="' + esc(k) + '">' + esc(k) + "</option>";
    }).join("");

    var total = sources.length;
    var papers = sources.filter(function (s) { return s.source !== "ansys_official" && (s.type === "article" || s.type === "preprint" || s.type === "proceedings-article" || s.type === "review"); }).length;
    var official = sources.filter(function (s) { return s.source === "ansys_official"; }).length;
    var books = total - papers - official;
    var doi = sources.filter(function (s) { return !!s.doi; }).length;
    var oa = sources.filter(function (s) { return !!s.is_oa; }).length;
    var stats = [
      [fmt(total), t("ev.stats.total")], [fmt(papers), t("ev.stats.papers")], [fmt(official), t("ev.stats.official")],
      [fmt(books), t("ev.stats.books")], [fmt(doi), t("ev.stats.doi")], [fmt(oa), t("ev.stats.oa")]
    ];
    document.getElementById("evStats").innerHTML = stats.map(function (s) { return "<div class=\"ev-stat\"><b>" + s[0] + "</b><span>" + esc(s[1]) + "</span></div>"; }).join("");
  }

  function evFiltered() {
    var q = ev.q.trim().toLowerCase();
    return sources.filter(function (s) {
      if (ev.type && s.type !== ev.type) return false;
      if (ev.year && String(s.year) !== String(ev.year)) return false;
      if (ev.lang && s.language !== ev.lang) return false;
      if (ev.oa && !s.is_oa) return false;
      if (!q) return true;
      var hay = ((s.title || "") + " " + (s.abstract || "") + " " + (s.topic || "") + " " + (s.venue || "") + " " + ((s.authors || []).join(" ")) + " " + (s.doi || "")).toLowerCase();
      return hay.indexOf(q) >= 0;
    });
  }

  function renderEvidence() {
    if (!window.ATLAS_SOURCES) return;
    buildEvFilters();
    var list = evFiltered();
    var total = list.length;
    var pages = Math.max(1, Math.ceil(total / ev.pageSize));
    if (ev.page > pages) ev.page = pages;
    var start = (ev.page - 1) * ev.pageSize;
    var page = list.slice(start, start + ev.pageSize);
    document.getElementById("evCount").textContent = total ? t("ev.showing").replace("{a}", start + 1).replace("{b}", start + page.length).replace("{n}", fmt(total)) : t("ev.none");
    var box = document.getElementById("evList");
    box.innerHTML = page.map(function (s) {
      var authors = (s.authors || []).slice(0, 4).join(", ") + ((s.authors || []).length > 4 ? " et al." : "");
      var links = [];
      if (s.landing_url) links.push('<a href="#" data-act="ext" data-url="' + esc(s.landing_url) + '">' + esc(t("ev.open")) + "</a>");
      if (s.oa_url && s.oa_url !== s.landing_url) links.push('<a href="#" data-act="ext" data-url="' + esc(s.oa_url) + '">' + esc(t("ev.pdf")) + "</a>");
      if (s.doi) links.push('<a href="#" data-act="ext" data-url="https://doi.org/' + esc(s.doi) + '">DOI: ' + esc(s.doi) + "</a>");
      return '<div class="ev-item"><h4>' + esc(s.title) + "</h4>" +
        '<div class="meta"><span class="type">' + esc((s.type || "").replace(/_/g, " ")) + "</span>" +
        (s.year ? "<span>" + esc(s.year) + "</span>" : "") +
        (s.venue ? "<span>" + esc(s.venue) + "</span>" : "") +
        (s.language ? "<span>" + esc(s.language) + "</span>" : "") +
        (s.is_oa ? '<span class="oa">open access</span>' : "") +
        (s.cited_by_count ? "<span>" + esc(t("ev.cited")) + " " + esc(s.cited_by_count) + "</span>" : "") +
        "</div>" +
        (authors ? '<div class="meta">' + esc(authors) + "</div>" : "") +
        (s.abstract ? '<p class="abs">' + esc(s.abstract) + "</p>" : "") +
        (links.length ? '<div class="links">' + links.join("") + "</div>" : "") +
        "</div>";
    }).join("");
    var pager = document.getElementById("evPager");
    pager.innerHTML = '<button data-act="ev-prev"' + (ev.page <= 1 ? " disabled" : "") + ">" + esc(t("ev.prev")) + "</button><span>" + ev.page + " / " + pages + '</span><button data-act="ev-next"' + (ev.page >= pages ? " disabled" : "") + ">" + esc(t("ev.next")) + "</button>";
  }

  /* ================================================================= guide view */
  function renderGuide() {
    var grid = document.getElementById("guideGrid");
    var h = "";
    for (var i = 1; i <= 6; i++) {
      h += '<div class="guide-card"><h3>' + esc(t("guide." + i + ".h")) + "</h3><p>" + esc(t("guide." + i + ".p")) + "</p></div>";
    }
    grid.innerHTML = h;
    var wf = document.getElementById("workflow");
    var steps = "";
    for (var j = 1; j <= 7; j++) {
      steps += '<div class="wf-step"><i>' + j + "</i>" + esc(t("wf." + j)) + "</div>";
      if (j < 7) steps += '<span class="wf-arrow">→</span>';
    }
    wf.innerHTML = "<h3>" + esc(t("wf.title")) + '</h3><div class="wf-row">' + steps + "</div>";
  }

  /* ================================================================ language */
  function applyLang() {
    document.documentElement.lang = lang === "zh" ? "zh-CN" : "en";
    document.getElementById("app").dataset.lang = lang;
    document.querySelectorAll("[data-i18n]").forEach(function (el) { el.textContent = t(el.dataset.i18n); });
    document.querySelectorAll("[data-i18n-ph]").forEach(function (el) { el.setAttribute("placeholder", t(el.dataset.i18nPh)); });
    document.querySelectorAll("[data-i18n-title]").forEach(function (el) { el.setAttribute("title", t(el.dataset.i18nTitle)); });
    document.querySelectorAll("#langToggle span").forEach(function (el) { el.classList.toggle("on", el.dataset.l === lang); });
    document.getElementById("statNodes").textContent = meta.nodes;
    document.getElementById("statEdges").textContent = meta.edges;
    document.getElementById("statSrc").textContent = fmt(6678);
    document.getElementById("tabSrcCount").textContent = fmt(6678);
    renderGroupList();
    renderNodeList();
    renderLegend();
    renderQuickStart();
    renderTemplates();
    renderGuide();
    if (state.selected) renderDetail(nodeById[state.selected]); else renderDetail(null);
    if (window.ATLAS_SOURCES) { evBuilt = false; buildEvFilters(); renderEvidence(); }
    updateLabelsText();
  }

  /* ================================================================== events */
  document.addEventListener("click", function (ev) {
    var el = ev.target.closest("[data-act]");
    if (!el) return;
    var act = el.dataset.act;
    if (act === "ext") {
      ev.preventDefault();
      openExternal(el.dataset.url);
      return;
    }
    if (act === "close") { clearSelection(); return; }
    if (act === "copy") { copyText(el.dataset.text); return; }
    if (act === "more") { expanded[el.dataset.key] = true; renderDetail(nodeById[state.selected]); return; }
    if (act === "goto") {
      var id = el.dataset.id;
      if (state.view !== "graph") switchView("graph");
      selectNode(id, true);
      return;
    }
    if (act === "goto-graph") {
      switchView("graph");
      selectNode(el.dataset.id, true);
      return;
    }
    if (act === "group") {
      var g = el.dataset.g;
      state.activeGroups[g] = !state.activeGroups[g];
      renderGroupList(); renderNodeList(); renderLegend(); applyVisibility();
      return;
    }
    if (act === "evidence") {
      switchView("evidence");
      ev.q = el.dataset.q || "";
      ev.page = 1;
      document.getElementById("evSearch").value = ev.q;
      ensureSources(function () { renderEvidence(); });
      return;
    }
    if (act === "ev-prev") { ev.page = Math.max(1, ev.page - 1); renderEvidence(); return; }
    if (act === "ev-next") { ev.page += 1; renderEvidence(); return; }
  });

  document.getElementById("tabs").addEventListener("click", function (ev) {
    var b = ev.target.closest(".tab");
    if (b) switchView(b.dataset.view);
  });

  document.getElementById("langToggle").addEventListener("click", function (ev) {
    var s = ev.target.closest("span[data-l]");
    if (!s) return;
    lang = s.dataset.l;
    localStorage.setItem("atlas.lang", lang);
    applyLang();
    toast(t("toast.lang"));
  });

  var searchEl = document.getElementById("search");
  searchEl.addEventListener("input", function () {
    state.query = searchEl.value;
    renderNodeList();
  });
  searchEl.addEventListener("keydown", function (ev) {
    if (ev.key === "Enter") {
      var first = filteredNodes()[0];
      if (first) {
        if (state.view !== "graph") switchView("graph");
        selectNode(first.id, true);
      }
    }
  });

  document.getElementById("groupAll").addEventListener("click", function () {
    var allOn = groupKeys.every(function (g) { return state.activeGroups[g]; });
    groupKeys.forEach(function (g) { state.activeGroups[g] = !allOn; });
    renderGroupList(); renderNodeList(); renderLegend(); applyVisibility();
  });

  document.getElementById("btnFocus").addEventListener("click", function () {
    if (state.selected) focusNode(state.selected, 58);
  });
  document.getElementById("btnLabels").addEventListener("click", function () {
    state.labelMode = (state.labelMode + 1) % 3;
  });
  document.getElementById("btnSpin").addEventListener("click", function () {
    state.spin = !state.spin;
    document.getElementById("btnSpin").classList.toggle("active", state.spin);
  });
  document.getElementById("btnReset").addEventListener("click", function () {
    camTween = {
      t0: performance.now(), dur: 700,
      fromPos: camera.position.clone(), toPos: new THREE.Vector3(0, 34, BASE_DIST),
      fromTarget: controls.target.clone(), toTarget: new THREE.Vector3(0, 0, 0)
    };
    clearSelection();
  });

  /* evidence filters */
  document.getElementById("evSearch").addEventListener("input", function (e) { ev.q = e.target.value; ev.page = 1; renderEvidence(); });
  document.getElementById("evType").addEventListener("change", function (e) { ev.type = e.target.value; ev.page = 1; renderEvidence(); });
  document.getElementById("evYear").addEventListener("change", function (e) { ev.year = e.target.value; ev.page = 1; renderEvidence(); });
  document.getElementById("evLang").addEventListener("change", function (e) { ev.lang = e.target.value; ev.page = 1; renderEvidence(); });
  document.getElementById("evOA").addEventListener("change", function (e) { ev.oa = e.target.checked; ev.page = 1; renderEvidence(); });
  document.getElementById("evClear").addEventListener("click", function () {
    ev = { q: "", type: "", year: "", lang: "", oa: false, page: 1, pageSize: 25 };
    document.getElementById("evSearch").value = "";
    document.getElementById("evType").value = "";
    document.getElementById("evYear").value = "";
    document.getElementById("evLang").value = "";
    document.getElementById("evOA").checked = false;
    renderEvidence();
  });

  document.addEventListener("keydown", function (ev) {
    if (ev.key === "/" && document.activeElement !== searchEl && !/input|textarea|select/i.test(document.activeElement.tagName)) {
      ev.preventDefault();
      searchEl.focus();
    }
    if (ev.key === "Escape") {
      if (document.activeElement === searchEl) { searchEl.blur(); }
      else if (state.selected) clearSelection();
    }
  });

  /* ==================================================================== boot */
  function boot() {
    initThree();
    applyLang();
    selectNode("domain:overview", false);
    controls.target.set(0, 0, 0);
    camera.position.set(0, 34, BASE_DIST);
    var h = (location.hash || "").replace("#", "");
    switchView(["graph", "templates", "evidence", "guide"].indexOf(h) >= 0 ? h : "graph");
    var deep = (new URLSearchParams(location.search)).get("node");
    if (deep && nodeById[deep]) {
      switchView("graph");
      selectNode(deep, true);
    }
  }
  boot();
})();
