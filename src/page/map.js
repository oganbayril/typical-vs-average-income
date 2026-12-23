(function () {
  var map = document.getElementById("map");
  var note = document.getElementById("year-note");
  var themes = __THEMES__;
  var views = __VIEWS__;
  var frameNotes = __FRAME_NOTES__;
  var T = __TRACES__;
  var GEO_LAT = __GEO_LAT__;
  var darkQuery = window.matchMedia("(prefers-color-scheme: dark)");
  var STORAGE_KEY = "tva-theme";

  var LATEST = __LATEST__;
  var OLDER = __OLDER__;          // latest view: countries with older data (dashed outline)
  var currentTheme = themes.light;
  var colorMode = "tiers";
  var current = LATEST;           // the frame on screen

  // ---- decorations: hatching (OECD) and older-data outlines -----------------
  // Plotly choropleths have no pattern fill or dashed outline, so the page
  // adds them to the country paths. Plotly resets fills and outlines when it
  // redraws (year, theme, colour view), never on hover or zoom/pan (those
  // only move the outlines), so decorating follows redraws only. Several
  // redraws in one screen frame (e.g. a theme change restyles four times)
  // are coalesced into one run on the next frame.
  var decoratePending = false;
  window.decorateRuns = 0;        // read by the browser check
  function scheduleDecorate() {
    if (decoratePending) { return; }
    decoratePending = true;
    window.requestAnimationFrame(function () { decoratePending = false; decorate(); });
  }
  // One pattern per OECD country, filled with the colour Plotly gave it
  // (tier colour or continuous colour), hatched in the surface colour.
  function patternFor(loc, fill) {
    var id = "hatch-" + loc;
    var pattern = document.getElementById(id);
    if (!pattern) {
      pattern = document.getElementById("hatch-key").cloneNode(true);
      pattern.id = id;
      document.getElementById("hatch-defs").appendChild(pattern);
    }
    pattern.querySelector("rect").setAttribute("fill", fill);
    pattern.querySelector("line").setAttribute("stroke", currentTheme.hatchLine);
    return "url(#" + id + ")";
  }
  function decorate() {
    window.decorateRuns += 1;
    var older = current === LATEST ? OLDER : [];
    map.querySelectorAll(".choroplethlayer g.trace").forEach(function (group) {
      var calc = group.__data__;
      if (!calc || !calc[0] || !calc[0].trace) { return; }
      var hatched = T.hatched.indexOf(calc[0].trace.index) >= 0;
      group.querySelectorAll("path").forEach(function (path) {
        var loc = path.__data__ && path.__data__.loc;
        if (hatched) {
          // Plotly writes each country's colour into the fill ATTRIBUTE on
          // every redraw (tier or continuous colour); the pattern takes that
          // colour, and the inline style (which wins over the attribute)
          // points the path at the pattern.
          var fill = path.getAttribute("fill");
          if (fill) { path.style.fill = patternFor(loc, fill); }
        }
        // Plotly never sets a dash, so it must be cleared here; colour and
        // width are reset by Plotly's own redraw.
        if (older.indexOf(loc) >= 0) {
          path.style.strokeDasharray = "4 2.5";
          path.style.stroke = currentTheme.olderLine;
          path.style.strokeWidth = "1.6px";
        } else {
          path.style.strokeDasharray = "";
        }
      });
    });
  }

  // ---- colour view: tiers or continuous ------------------------------------
  // Both read the same z values (the ratio): in Tiers each trace's scale is
  // one flat colour; in Continuous the tier traces share one smooth scale.
  var COLOR_KEY = "tva-colors";
  function storedColorMode() {
    try { return localStorage.getItem(COLOR_KEY) === "continuous" ? "continuous" : "tiers"; } catch (e) { return "tiers"; }
  }
  function applyColors() {
    var theme = currentTheme, continuous = colorMode === "continuous";
    var scales = T.choropleths.map(function (index, position) {
      return continuous && index !== T.noData ? theme.continuous : theme.scales[position];
    });
    Plotly.restyle(map, { colorscale: scales, "marker.line.color": theme.border }, T.choropleths);
    var bar = {};
    Object.keys(theme.colorbar).forEach(function (key) { bar[key] = theme.colorbar[key]; });
    bar.visible = continuous;
    Plotly.restyle(map, bar, [T.colorbar]);
    // In Continuous the tier swatches would be misleading: keep only No data
    // and the circle in the legend.
    var show = T.legend.map(function (index, position) { return !continuous || position >= T.tierCount; });
    Plotly.restyle(map, { showlegend: show }, T.legend);
    document.querySelectorAll("[data-color-mode]").forEach(function (button) {
      button.setAttribute("aria-pressed", String(button.dataset.colorMode === colorMode));
    });
    scheduleDecorate();
  }

  // ---- theme ------------------------------------------------------------
  function storedChoice() {
    try { return localStorage.getItem(STORAGE_KEY) || "system"; } catch (e) { return "system"; }
  }
  function storeChoice(choice) {
    try { localStorage.setItem(STORAGE_KEY, choice); } catch (e) {}
  }
  function modeFor(choice) {
    if (choice === "light" || choice === "dark") { return choice; }
    return darkQuery.matches ? "dark" : "light";
  }
  function applyTheme(choice) {
    var mode = modeFor(choice);
    document.documentElement.setAttribute("data-theme", mode);
    document.documentElement.setAttribute("data-theme-choice", choice);
    document.querySelectorAll("[data-theme-button]").forEach(function (button) {
      button.setAttribute("aria-pressed", String(button.dataset.themeButton === choice));
    });
    var theme = themes[mode];
    currentTheme = theme;
    // Frames carry no colours, so these changes hold for every year.
    Plotly.restyle(map, { "marker.color": theme.marker }, [T.marker]);
    Plotly.restyle(map, { "marker.color": theme.ring }, [T.ring]);
    Plotly.restyle(map, { "marker.color": theme.legendColors, "marker.line.color": theme.legendColors }, T.legend);
    Plotly.relayout(map, theme.layout);
    applyColors();
  }

  // ---- views: presets, zoom and pan -----------------------------------------
  // Unchanged from food-housing-spending-share: Plotly's own drag / wheel
  // handling is blocked, and every change passes through limitView() before
  // it is drawn (never zoomed out beyond World, never rotated, panning limited).
  var WHEEL_RATE = 0.002;
  var LAT_MAX = GEO_LAT[1], LAT_MIN = GEO_LAT[0];
  var EDGE_LON = 179.999;

  function subplot() { return map._fullLayout.geo._subplot; }
  function frameBox(sp) {
    var c = sp.clipRect.node();
    return { x: +c.getAttribute("x"), y: +c.getAttribute("y"),
             w: +c.getAttribute("width"), h: +c.getAttribute("height") };
  }
  var MARGINS = __MARGINS__;
  function marginsFor(sp) {
    var p = sp.projection, box = frameBox(sp);
    var pxPerLon = Math.abs(p([1, 0])[0] - p([0, 0])[0]);
    var pxNorth = Math.abs(p([0, LAT_MAX])[1] - p([0, LAT_MAX + MARGINS.y_cap_lat])[1]);
    var pxSouth = Math.abs(p([0, LAT_MIN - MARGINS.y_cap_lat])[1] - p([0, LAT_MIN])[1]);
    return {
      x: Math.min(MARGINS.x_fraction * box.w, MARGINS.x_cap_lon * pxPerLon),
      y: Math.min(MARGINS.y_fraction * box.h, pxNorth, pxSouth)
    };
  }
  function within(value, low, high) { return Math.min(Math.max(value, low), high); }
  function limitView(sp) {
    var p = sp.projection, box = frameBox(sp);
    if (p.scale() < sp.fitScale) { p.scale(sp.fitScale); }
    var r = p.rotate();
    if (r[0] !== 0 || r[1] !== 0 || r[2] !== 0) { p.rotate([0, 0, 0]); }
    var world = p.scale() <= sp.fitScale * 1.0001;
    var margin = world ? { x: 0, y: 0 } : marginsFor(sp);
    var t = p.translate();
    var yNorth = p([0, LAT_MAX])[1], ySouth = p([0, LAT_MIN])[1];
    var top = box.y, bottom = box.y + box.h, dy;
    if (world || ySouth - yNorth < box.h - 2 * margin.y) {
      dy = (top + bottom) / 2 - (yNorth + ySouth) / 2;
    } else {
      dy = within(0, (bottom - margin.y) - ySouth, (top + margin.y) - yNorth);
    }
    p.translate([t[0], t[1] + dy]);
    t = p.translate();
    var centreX = box.x + box.w / 2;
    var latTop = within(p.invert([centreX, top])[1], LAT_MIN, LAT_MAX);
    var latBottom = within(p.invert([centreX, bottom])[1], LAT_MIN, LAT_MAX);
    var widest = (latTop > 0 && latBottom < 0) ? 0
               : (Math.abs(latTop) < Math.abs(latBottom) ? latTop : latBottom);
    var left = p([-EDGE_LON, widest])[0], right = p([EDGE_LON, widest])[0];
    var dx;
    if (world || right - left < box.w - 2 * margin.x) {
      dx = centreX - (p([-EDGE_LON, 0])[0] + p([EDGE_LON, 0])[0]) / 2;
    } else {
      dx = within(0, (box.x + box.w - margin.x) - right, (box.x + margin.x) - left);
    }
    p.translate([t[0] + dx, t[1]]);
  }
  function syncLayout(emit) {
    var sp = subplot(), p = sp.projection, centre = p.invert(sp.midPt);
    var values = { scale: p.scale() / sp.fitScale, lon: centre[0], lat: centre[1] };
    [map.layout, map._fullLayout].forEach(function (layout) {
      layout.geo = layout.geo || {};
      layout.geo.projection = layout.geo.projection || {};
      layout.geo.projection.scale = values.scale;
      layout.geo.projection.rotation = layout.geo.projection.rotation || {};
      layout.geo.projection.rotation.lon = 0;
      layout.geo.center = layout.geo.center || {};
      layout.geo.center.lon = values.lon;
      layout.geo.center.lat = values.lat;
    });
    if (emit) {
      map.emit("plotly_relayout", { "geo.projection.scale": values.scale, "geo.center.lon": values.lon,
                                    "geo.center.lat": values.lat, "geo.projection.rotation.lon": 0 });
    }
  }
  function atWorld(sp) { return sp.projection.scale() <= sp.fitScale * 1.0001; }
  var mapFrame = document.querySelector(".map-frame");
  function updateTouchMode(sp) { mapFrame.classList.toggle("zoomed", !atWorld(sp)); }
  var renderPending = false;
  function draw(sp) {
    limitView(sp);
    syncLayout(false);
    if (renderPending) { return; }
    renderPending = true;
    window.requestAnimationFrame(function () {
      renderPending = false;
      var current = subplot();
      current.render(true);
      updateTouchMode(current);
    });
  }
  function zoomAt(point, factor) {
    var sp = subplot(), p = sp.projection;
    var k0 = p.scale(), k = Math.max(sp.fitScale, k0 * factor);
    if (Math.abs(k - k0) < 1e-9) { return; }
    var t = p.translate(), ratio = k / k0;
    p.scale(k);
    p.translate([point[0] - (point[0] - t[0]) * ratio, point[1] - (point[1] - t[1]) * ratio]);
    draw(sp);
  }
  function panBy(dx, dy) {
    var sp = subplot(), p = sp.projection, t = p.translate();
    p.translate([t[0] + dx, t[1] + dy]);
    draw(sp);
  }
  function framePoint(sp, clientX, clientY) {
    // Measured from the whole drawing, not from the map layer: when zoomed in, the
    // circles on countries outside the frame make that layer wider than the frame.
    var rect = sp.framework.node().ownerSVGElement.getBoundingClientRect();
    return [clientX - rect.left, clientY - rect.top];
  }
  function onMapArea(event) {
    return event.target && event.target.closest && event.target.closest("#map .geo");
  }
  var gestureTimer = null;
  function scheduleGestureEnd() {
    window.clearTimeout(gestureTimer);
    gestureTimer = window.setTimeout(function () { syncLayout(true); }, 250);
  }
  map.addEventListener("wheel", function (event) {
    if (!onMapArea(event)) { return; }
    event.preventDefault();
    event.stopPropagation();
    var sp = subplot();
    var delta = event.deltaY * (event.deltaMode ? 120 : 1);
    if (delta > 0 && atWorld(sp)) { return; }
    zoomAt(framePoint(sp, event.clientX, event.clientY), Math.pow(2, -delta * WHEEL_RATE));
    scheduleGestureEnd();
  }, { capture: true, passive: false });

  var pointers = {};
  var pinchDistance = null;
  function pointerList() { return Object.keys(pointers).map(function (id) { return pointers[id]; }); }
  ["mousedown", "touchstart", "dblclick"].forEach(function (type) {
    map.addEventListener(type, function (event) { if (onMapArea(event)) { event.stopPropagation(); } }, true);
  });
  map.addEventListener("pointerdown", function (event) {
    // Main button only (touch and pen report 0 too).
    if (!onMapArea(event) || event.button !== 0) { return; }
    event.stopPropagation();
    pointers[event.pointerId] = { x: event.clientX, y: event.clientY };
    var list = pointerList();
    if (list.length === 2) {
      pinchDistance = Math.hypot(list[0].x - list[1].x, list[0].y - list[1].y);
    }
    if (!atWorld(subplot()) || list.length === 2) {
      event.preventDefault();
      try { event.target.setPointerCapture(event.pointerId); } catch (e) {}
    }
  }, true);
  window.addEventListener("pointermove", function (event) {
    var previous = pointers[event.pointerId];
    if (!previous) { return; }
    // The release can get lost (e.g. to a menu): stop dragging once no button is held.
    if (event.pointerType === "mouse" && event.buttons === 0) { endPointer(event); return; }
    var current = { x: event.clientX, y: event.clientY };
    pointers[event.pointerId] = current;
    var list = pointerList(), sp = subplot();
    if (list.length === 2 && pinchDistance) {
      var distance = Math.hypot(list[0].x - list[1].x, list[0].y - list[1].y);
      var middle = framePoint(sp, (list[0].x + list[1].x) / 2, (list[0].y + list[1].y) / 2);
      zoomAt(middle, distance / pinchDistance);
      pinchDistance = distance;
    } else if (list.length === 1 && !atWorld(sp)) {
      panBy(current.x - previous.x, current.y - previous.y);
    }
  });
  function endPointer(event) {
    if (!pointers[event.pointerId]) { return; }
    delete pointers[event.pointerId];
    if (pointerList().length < 2) { pinchDistance = null; }
    if (pointerList().length === 0) { syncLayout(true); }
  }
  window.addEventListener("pointerup", endPointer);
  window.addEventListener("pointercancel", endPointer);

  // Tap -> tooltip on touch screens (see food-housing-spending-share).
  var TAP_MS = 500, TAP_PX = 10;
  var touchStart = null;
  map.addEventListener("pointerdown", function (event) {
    if (event.pointerType !== "touch" || !onMapArea(event)) { return; }
    touchStart = event.isPrimary ? { x: event.clientX, y: event.clientY, time: event.timeStamp, moved: 0 } : null;
  }, true);
  window.addEventListener("pointermove", function (event) {
    if (!touchStart || !event.isPrimary || event.pointerType !== "touch") { return; }
    touchStart.moved = Math.max(touchStart.moved,
      Math.hypot(event.clientX - touchStart.x, event.clientY - touchStart.y));
  });
  window.addEventListener("pointerup", function (event) {
    var start = touchStart;
    touchStart = null;
    if (!start || !event.isPrimary || event.pointerType !== "touch") { return; }
    if (event.timeStamp - start.time > TAP_MS || start.moved > TAP_PX) { return; }
    var x = event.clientX, y = event.clientY;
    window.requestAnimationFrame(function () {
      var target = document.elementFromPoint(x, y);
      if (!target) { return; }
      target.dispatchEvent(new MouseEvent("mousemove", {
        clientX: x, clientY: y, bubbles: true, cancelable: true, view: window
      }));
    });
  });
  document.addEventListener("pointerdown", function (event) {
    if (event.pointerType === "touch" && !onMapArea(event)) { Plotly.Fx.unhover(map); }
  }, true);

  function relayoutFor(name) {
    var v = views[name];
    return { "geo.projection.scale": v.scale, "geo.center.lon": v.lon,
             "geo.center.lat": v.lat, "geo.projection.rotation.lon": 0 };
  }
  function currentView() {
    var geo = map.layout.geo || {}, projection = geo.projection || {}, center = geo.center || {};
    return {
      scale: projection.scale == null ? 1 : projection.scale,
      lon: center.lon == null ? views.world.lon : center.lon,
      lat: center.lat == null ? views.world.lat : center.lat
    };
  }
  var settling = false;
  function enforceLimits() {
    var sp = subplot(), p = sp.projection;
    // While the map is still being drawn, the subplot has no projection yet.
    // Plotly's own "responsive" resize can emit plotly_relayout in that
    // moment (seen on first visits at phone widths in Edge, when a window
    // resize lands during the first draw): nothing to limit then.
    if (!p) { return; }
    var before = [p.scale(), p.translate()[0], p.translate()[1]].concat(p.rotate());
    limitView(sp);
    var after = [p.scale(), p.translate()[0], p.translate()[1]].concat(p.rotate());
    var changed = before.some(function (value, i) { return Math.abs(value - after[i]) > 1e-6; });
    if (changed) {
      settling = true;
      sp.render(true);
      syncLayout(true);
      settling = false;
    }
    updateTouchMode(sp);
    markPreset();
  }
  function markPreset() {
    var now = currentView();
    document.querySelectorAll("[data-view]").forEach(function (button) {
      var v = views[button.dataset.view];
      var same = Math.abs(now.scale - v.scale) < 1e-3 && Math.abs(now.lon - v.lon) < 1e-2 &&
                 Math.abs(now.lat - v.lat) < 1e-2;
      button.setAttribute("aria-pressed", String(same));
    });
  }
  map.on("plotly_relayout", function () {
    if (!settling) { enforceLimits(); }
  });
  // Every full redraw (year, theme, colour view, view preset) resets fills
  // and outlines: decorate again (coalesced to one run per screen frame).
  map.on("plotly_afterplot", scheduleDecorate);

  // ---- legend layout by map width ------------------------------------------
  var legendLayouts = __LEGENDS__;
  var legendMode = "side";
  function legendModeFor(width) {
    if (width >= 1000) { return "side"; }
    if (width >= 600) { return "top"; }
    return "compact";
  }
  function fitLegend() {
    var mode = legendModeFor(map.clientWidth);
    if (mode === legendMode) { return; }
    legendMode = mode;
    var chosen = legendLayouts[mode];
    Plotly.restyle(map, { name: chosen.names }, T.legend);
    Plotly.restyle(map, chosen.colorbar, [T.colorbar]);
    Plotly.relayout(map, chosen.layout);
  }
  var resizeTimer = null;
  window.addEventListener("resize", function () {
    window.clearTimeout(resizeTimer);
    resizeTimer = window.setTimeout(fitLegend, 150);
  });

  // ---- years: note, Play / Pause -------------------------------------------
  var frames = __FRAMES__;
  var playButton = document.querySelector("[data-play]");
  function showFrame(name) {
    current = String(name);
    note.textContent = frameNotes[current] || "";
    scheduleDecorate();   // the older-data outlines belong to the latest view only
  }
  map.on("plotly_sliderchange", function (event) { showFrame(event.step.label); });
  map.on("plotly_animatingframe", function (event) { showFrame(event.name); });
  map.on("plotly_animated", scheduleDecorate);
  function setPlaying(playing) {
    playButton.setAttribute("aria-pressed", String(playing));
    playButton.textContent = playing ? "Pause" : "Play";
  }
  function play() {
    // Through the years from the one after the current; from the first year
    // when starting at Latest or the end. Ends at Latest.
    var start = frames.indexOf(current) + 1;
    if (start <= 0 || start >= frames.length) { start = 0; }
    setPlaying(true);
    Plotly.animate(map, frames.slice(start), {
      mode: "immediate", frame: { duration: 700, redraw: true }, transition: { duration: 0 }
    }).then(function () { setPlaying(false); }, function () { setPlaying(false); });
  }
  function pause() {
    Plotly.animate(map, [null], {
      mode: "immediate", frame: { duration: 0, redraw: false }, transition: { duration: 0 }
    }).catch(function () {});
    setPlaying(false);
  }
  playButton.addEventListener("click", function () {
    if (playButton.getAttribute("aria-pressed") === "true") { pause(); } else { play(); }
  });

  // ---- wiring -------------------------------------------------------------
  document.querySelectorAll("[data-theme-button]").forEach(function (button) {
    button.addEventListener("click", function () {
      storeChoice(button.dataset.themeButton);
      applyTheme(button.dataset.themeButton);
    });
  });
  darkQuery.addEventListener("change", function () {
    if (storedChoice() === "system") { applyTheme("system"); }
  });
  document.querySelectorAll("[data-view]").forEach(function (button) {
    button.addEventListener("click", function () {
      Plotly.relayout(map, relayoutFor(button.dataset.view)).catch(function () {});
    });
  });
  document.querySelectorAll("[data-color-mode]").forEach(function (button) {
    button.addEventListener("click", function () {
      colorMode = button.dataset.colorMode;
      try { localStorage.setItem(COLOR_KEY, colorMode); } catch (e) {}
      applyColors();
    });
  });

  window.initMap = function () {
    colorMode = storedColorMode();
    showFrame(__DEFAULT_FRAME__);
    applyTheme(storedChoice());
    fitLegend();
    markPreset();
    // Plotly sizes the legend and slider from the font on screen when it
    // draws. If the web fonts (Inter, Fraunces) arrive later, measure again.
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(function () { Plotly.Plots.resize(map); });
    }
  };
  if (window.mapDrawn) { window.initMap(); }
})();
