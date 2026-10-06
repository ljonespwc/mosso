/* V9 playback and note effects, with recording-driven atmospheric dynamics.
   No video frames, synthesized sound, wall-clock drift, or accumulated particles. */
"use strict";
import { detectPatterns } from "./patterns.mjs?v=blooms-2";
import { PatternRenderer } from "./pattern-effects.mjs?v=grand-staff-1";
import { NoteTimeline, InstrumentActivity, validateScore, measureAtBeat } from "./timeline.mjs?v=measure-map-1";
import { preparePortraitFrames, prepareLabelColors } from "./portraits.mjs?v=active-labels-1";
import { preparePartBounds } from "./score-layout.mjs";
import { heightScoreView, drawScoreFurniture } from "./score-view.mjs";
import { ScoreTiles } from "./score-tiles.mjs";
import { DynamicsRenderer } from "./dynamics.mjs";
import { setupInformationPanel } from "./information-panel.mjs";
import { setupBackground } from "./background.mjs?v=piece-defaults-1";
import { readPlayerPreferences, savePlayerPreferences } from "./player-preferences.mjs";
import { setupPlayerSharing } from "./player-sharing.mjs";
import { setupPlayCelebration } from "./play-celebration.mjs";
import { LuminousWakes } from "./luminous-wakes.mjs";
import { EnsembleBurst } from "./ensemble-burst.mjs";
(() => {
  setupInformationPanel();
  setupPlayerSharing();
  setupPlayCelebration();
  const $ = (id) => document.getElementById(id);
  const audio = $("audio"),
    canvas = $("stage"),
    ctx = canvas.getContext("2d", { alpha: false });
  const preferences = readPlayerPreferences();
  audio.volume = preferences.volume ?? audio.volume;
  audio.muted = preferences.muted ?? audio.muted;
  const play = $("play"),
    seek = $("seek"),
    loading = $("loading"),
    message = $("message");
  const clamp = (n, lo, hi) => Math.max(lo, Math.min(hi, n));
  const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
  const heightLayout = $("player").dataset.scoreFit === "height";
  const desktopScore = matchMedia("(min-width: 1101px) and (min-height: 600px)");
  let view = null;
  let data,
    L,
    atlases,
    back,
    ready = false,
    busy = false,
    animation = 0,
    ratio = 1;
  let seekToken = 0,
    seekResume = false,
    lastUITime = -1;
  let focusedPart = null,
    patterns,
    patternRenderer,
    timeline,
    cancelPosition = null;
  let instrumentLabelFont = '700 19px Arial, sans-serif';
  let active, hits, instrumentActivity, portraitFrames, portraitScales, labelColors, labelOffsets;
  let dynamics, background, wakes, burst;
  const recent = [];
  const scoreCanvas = document.createElement("canvas"),
    effectCanvas = document.createElement("canvas");
  const readMask = document.createElement("canvas"),
    edgeMask = document.createElement("canvas");
  let sc, fx, tileCache;
  const assetBase = new URL($("player").dataset.assets || "assets/", location.href);
  const assetURL = (src) => {
    const url = new URL(src, assetBase);
    if (data?.assetRevision) url.searchParams.set("v", data.assetRevision);
    return url.href;
  };
  const image = (src) =>
    new Promise((resolve, reject) => {
      const im = new Image();
      im.onload = () => resolve(im);
      im.onerror = () => reject(new Error("Could not load " + src));
      im.src = assetURL(src);
    });
  const timeText = (n) =>
    `${Math.floor(n / 60)}:${String(Math.floor(n % 60)).padStart(2, "0")}`;
  const impact = (age) => (age >= 0 && age < 0.24 ? Math.exp(-age / 0.065) : 0);
  const rgba = (rgb, opacity) =>
    `rgba(${rgb.join(",")},${clamp(opacity, 0, 1)})`;

  function musicalBeat(t) {
    const a = data.anchors;
    let lo = 0,
      hi = a.length - 1;
    if (t <= a[0].time) return a[0].beat;
    if (t >= a[hi].time) return a[hi].beat;
    while (hi - lo > 1) {
      const mid = (hi + lo) >> 1;
      if (a[mid].time <= t) lo = mid;
      else hi = mid;
    }
    return (
      a[lo].beat +
      ((a[hi].beat - a[lo].beat) * (t - a[lo].time)) / (a[hi].time - a[lo].time)
    );
  }
  function sprite(context, index, x, y, opacity = 1) {
    if (opacity <= 0) return;
    const [sheet, sx, sy, w, h, dx, dy] = data.sprites[index];
    context.globalAlpha = clamp(opacity, 0, 1);
    context.drawImage(
      atlases[sheet],
      sx,
      sy,
      w,
      h,
      x + dx,
      y + dy,
      w / data.assetScale,
      h / data.assetScale,
    );
    context.globalAlpha = 1;
  }
  function stroke(context, x1, y1, x2, y2, color, width = 1) {
    context.strokeStyle = color;
    context.lineWidth = width;
    context.beginPath();
    context.moveTo(x1, y1);
    context.lineTo(x2, y2);
    context.stroke();
  }
  function makeMask(target, withPast) {
    target.width = scoreCanvas.width;
    target.height = scoreCanvas.height;
    const c = target.getContext("2d"),
      g = c.createLinearGradient(0, 0, target.width, 0);
    for (let i = 0; i <= 180; i++) {
      const x = L.LEFT + (i / 180) * L.CW;
      const fade =
        clamp((x - L.LEFT) / 42, 0, 1) * clamp((L.RIGHT - x) / 85, 0, 1);
      const past = withPast
        ? 0.23 + 0.53 / (1 + Math.exp(clamp((L.NOW - x) / 40, -30, 30)))
        : 1;
      g.addColorStop(i / 180, `rgba(255,255,255,${fade * past})`);
    }
    c.fillStyle = g;
    c.fillRect(0, 0, target.width, target.height);
  }
  function resize() {
    if (!ready || canvas.clientWidth <= 0 || canvas.clientHeight <= 0) return;
    const previousView = view;
    view = heightLayout && desktopScore.matches
      ? heightScoreView(data.layout, canvas.clientWidth, canvas.clientHeight) : null;
    Object.assign(L, {
      W: view?.width ?? data.layout.W,
      RIGHT: view?.right ?? data.layout.RIGHT,
      NOW: view?.now ?? data.layout.NOW,
    });
    L.CW = L.RIGHT - L.LEFT;
    ratio = Math.min(
      2,
      Math.max(
        0.35,
        (view?.scale ?? canvas.clientWidth / L.W) * (window.devicePixelRatio || 1),
      ),
    );
    const width = Math.round(L.W * ratio),
      height = Math.round((view?.height ?? L.H) * ratio);
    if (canvas.width === width && canvas.height === height && sc &&
      previousView?.width === view?.width && previousView?.top === view?.top) return;
    canvas.width = width;
    canvas.height = height;
    for (const layer of [scoreCanvas, effectCanvas]) {
      layer.width = Math.ceil(L.CW * ratio);
      layer.height = Math.ceil(L.CH * ratio);
    }
    sc = scoreCanvas.getContext("2d");
    fx = effectCanvas.getContext("2d");
    makeMask(readMask, true);
    makeMask(edgeMask, false);
    positionInstrumentRows();
    tileCache.prefetch(audio.currentTime)?.then(loaded => {
      if (loaded) draw(audio.currentTime);
    }).catch(fail);
    draw(audio.currentTime);
  }
  function resetLayer(context, layer) {
    context.setTransform(1, 0, 0, 1, 0, 0);
    context.clearRect(0, 0, layer.width, layer.height);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
  }
  function mask(context, im) {
    context.save();
    context.setTransform(1, 0, 0, 1, 0, 0);
    context.globalCompositeOperation = "destination-in";
    context.drawImage(im, 0, 0);
    context.restore();
  }
  function setFocus(part) {
    if (!ready) return;
    if (
      part !== null &&
      (!Number.isInteger(part) || part < 0 || part >= data.piece.parts.length)
    )
      return;
    focusedPart = focusedPart === part ? null : part;
    for (const button of $("instrument-rows").children)
      button.setAttribute(
        "aria-pressed",
        Number(button.dataset.part) === focusedPart ? "true" : "false",
      );
    $("focus-status").textContent =
      focusedPart === null
        ? "All instruments shown"
        : `${data.piece.parts[focusedPart].name} in focus`;
    draw(audio.currentTime);
  }
  function createInstrumentRows() {
    const rows = $("instrument-rows");
    rows.replaceChildren();
    const count = data.piece.parts.length;
    data.piece.parts.forEach((part, index) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "instrument-row";
      button.dataset.part = index;
      button.setAttribute("aria-label", `Focus ${part.name}`);
      button.setAttribute("aria-pressed", "false");
      button.setAttribute("aria-describedby", "focus-help");
      button.title = `Focus ${part.name}; click again to restore all instruments`;
      button.style.setProperty("--part-color", part.color);
      const label = document.createElement("span");
      label.className = "focus-tag";
      label.textContent = "FOCUS";
      label.setAttribute("aria-hidden", "true");
      button.append(label);
      button.addEventListener("click", () => setFocus(index));
      rows.append(button);
    });
    positionInstrumentRows();
    canvas.setAttribute(
      "aria-label",
      `Scrolling score for ${count} instrument parts: ${data.piece.parts.map((p) => p.name).join(", ")}. Select a row to focus its notation and effects.`,
    );
  }
  function positionInstrumentRows() {
    const height = view?.height ?? L.H, offset = view?.top ?? 0;
    for (const button of $("instrument-rows").children) {
      const [top, bottom] = L.PART_BOUNDS[Number(button.dataset.part)];
      Object.assign(button.style, {
        left: `${55 / L.W * 100}%`, width: `${(L.RIGHT - 55) / L.W * 100}%`,
        top: `${(top - offset) / height * 100}%`, height: `${(bottom - top) / height * 100}%`,
      });
    }
  }
  function drawBackdrop(context, image) {
    if (view) drawScoreFurniture(context, image, data.layout, L);
    else context.drawImage(image, 0, 0, L.W, L.H);
  }
  function draw(time) {
    if (!ready || !tileCache.has(time)) return;
    const t = time - L.LEAD;
    // A fractional backing scale can leave a partially covered edge pixel.
    // Clear just that border so repeated redraws cannot accumulate its color.
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, 1, canvas.height);
    ctx.clearRect(0, 0, canvas.width, 1);
    ctx.clearRect(canvas.width - 1, 0, 1, canvas.height);
    ctx.clearRect(0, canvas.height - 1, canvas.width, 1);
    ctx.setTransform(ratio, 0, 0, ratio, 0, -(view?.top ?? 0) * ratio);
    ctx.globalAlpha = 1;
    if (!background?.draw(ctx)) drawBackdrop(ctx, back);
    dynamics.draw(ctx, time, focusedPart, reducedMotion.matches);
    ctx.save();
    ctx.translate(L.LEFT, L.SCORETOP);
    wakes.draw(ctx, t, focusedPart, reducedMotion.matches);
    burst.draw(ctx, t, focusedPart, reducedMotion.matches);
    ctx.restore();
    instrumentActivity.at(t, active);
    hits.fill(0);
    timeline.at(t, recent);
    for (const n of recent) {
      const age = t - n.start;
      if (n.attack) hits[n.part] = Math.max(hits[n.part], impact(age));
    }
    ctx.font = instrumentLabelFont;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'alphabetic';
    data.piece.parts.forEach((part, p) => {
      const visible = focusedPart === null || p === focusedPart;
      const frames = portraitFrames[p],
        step = Math.round(active[p] * (frames.length - 1)),
        frame = frames[step],
        scale = portraitScales[p];
      ctx.drawImage(
        frame.image,
        82 + (frame.dx - frame.width / 2) * scale,
        L.CY[p] - frame.height * scale / 2,
        frame.width * scale, frame.height * scale,
      );
      ctx.fillStyle = labelColors[p][step];
      ctx.fillText(part.name, 134, L.CY[p] + labelOffsets[p], 132);
      if (visible && hits[p] > 0.015)
        stroke(
          ctx,
          L.NOW,
          L.CY[p] - 22 * L.K,
          L.NOW,
          L.CY[p] + 22 * L.K,
          rgba(
            part.rgb.map((c) => Math.round(c * (0.22 + 0.78 * hits[p]))),
            1,
          ),
          1.5 + hits[p] * 1.6,
        );
    });
    resetLayer(sc, scoreCanvas);
    resetLayer(fx, effectCanvas);
    const scroll = L.PAD + L.SPEED * t - (L.NOW - L.LEFT);
    for (
      let i = tileCache.first(time), last = tileCache.last(time);
      i <= last;
      i++
    ) {
      const im = tileCache.images.get(i);
      sc.drawImage(im, i * L.TW - scroll, 0, L.TW, L.CH);
    }
    mask(sc, readMask);
    // Weave and the older repeat fans stay off; actual note attacks remain.
    patternRenderer.draw(fx, t, focusedPart, reducedMotion.matches, true,
      focusedPart === null ? burst.replacementIds : null);
    for (const n of recent) {
      if (focusedPart !== null && n.part !== focusedPart) continue;
      const age = t - n.start;
      if (t >= Math.max(n.end + 0.11, n.start + 0.27)) continue;
      const strength =
        t > n.end ? Math.max(0, 1 - (t - n.end) / 0.11) ** 1.6 : 1;
      const x = L.NOW + (n.start - t) * L.SPEED - L.LEFT,
        y = n.y - L.SCORETOP;
      sprite(fx, n.glyph, x, y, strength);
      const punch = n.attack ? impact(age) : 0;
      if (punch) sprite(fx, n.pulse, x, y, punch);
      if (
        !n.attack ||
        age >= 0.27 ||
        reducedMotion.matches ||
        patterns.byNote.has(n.id)
      )
        continue;
      const rgb = data.piece.parts[n.part].rgb;
      if (age < 0.18) {
        fx.strokeStyle = rgba(rgb, (195 / 255) * (1 - age / 0.18) ** 1.4);
        fx.lineWidth = 1.3;
        fx.beginPath();
        fx.arc(x, y, 6 + age * 50, 0, Math.PI * 2);
        fx.stroke();
      }
      if (age < 0.055) {
        const r = 3.3 + punch * 1.4;
        fx.fillStyle = rgba([240, 251, 255], (230 / 255) * punch);
        fx.beginPath();
        fx.roundRect(x - r * 1.25, y - r * 0.65, r * 2.5, r * 1.3, 2);
        fx.fill();
      }
      const upper = L.PART_BOUNDS[n.part][0] + 3 - L.SCORETOP,
        lower = L.PART_BOUNDS[n.part][1] - 3 - L.SCORETOP;
      for (const [vx, vy, size, kind] of n.particles) {
        const sx = x + vx * age,
          sy = y + vy * age + 130 * age * age;
        if (sy - size < upper || sy + size > lower) continue;
        const opacity = (245 / 255) * (1 - age / 0.27) ** 1.3,
          before = Math.max(0, age - 0.024);
        if (kind === 0)
          stroke(
            fx,
            x + vx * before,
            clamp(y + vy * before + 130 * before * before, upper, lower),
            sx,
            sy,
            rgba(rgb, opacity * 0.5),
          );
        fx.fillStyle = rgba(
          rgb.map((c) => Math.round(c * 0.55 + 255 * 0.45)),
          opacity,
        );
        if (kind === 1) {
          fx.beginPath();
          fx.moveTo(sx, sy - size * 1.5);
          fx.lineTo(sx + size, sy);
          fx.lineTo(sx, sy + size * 1.5);
          fx.lineTo(sx - size, sy);
          fx.closePath();
          fx.fill();
        } else fx.fillRect(sx - size, sy - size * 0.65, size * 2, size * 1.3);
      }
    }
    mask(fx, edgeMask);
    ctx.drawImage(
      scoreCanvas,
      0,
      0,
      scoreCanvas.width,
      scoreCanvas.height,
      L.LEFT,
      L.SCORETOP,
      L.CW,
      L.CH,
    );
    ctx.drawImage(
      effectCanvas,
      0,
      0,
      effectCanvas.width,
      effectCanvas.height,
      L.LEFT,
      L.SCORETOP,
      L.CW,
      L.CH,
    );
    if (focusedPart !== null) {
      ctx.fillStyle = "rgba(8,14,21,.76)";
      data.piece.parts.forEach((_, p) => {
        const [top, bottom] = L.PART_BOUNDS[p], height = bottom - top;
        if (p !== focusedPart)
          ctx.fillRect(
            55,
            p === 0 ? L.SCORETOP : top,
            L.RIGHT - 55,
            height + (p === 0 ? L.TOP - L.SCORETOP : 0),
          );
      });
    }
    const bar = measureAtBeat(data.piece, musicalBeat(Math.max(t, 0)));
    if (Math.abs(time - lastUITime) > 0.08 || audio.paused) {
      updatePosition(time, bar);
      lastUITime = time;
    }
  }
  function updatePosition(time, bar) {
    const shownTime = time >= L.DURATION - 0.01 ? Math.ceil(L.DURATION) : time;
    seek.value = time;
    seek.style.setProperty("--progress", `${(time / L.DURATION) * 100}%`);
    seek.setAttribute(
      "aria-valuetext",
      `${timeText(shownTime)} of ${timeText(Math.ceil(L.DURATION))}`,
    );
    $("elapsed").textContent = timeText(shownTime);
    const written = data.piece.source_measures?.[bar - 1] ?? bar;
    $("bar").textContent = `Bar ${written} / ${data.piece.written_bars ?? data.piece.bars}`;
  }
  function controls() {
    const playing = !audio.paused;
    play.setAttribute(
      "aria-label",
      playing ? "Pause" : audio.ended ? "Replay" : "Play",
    );
    $("play-label").textContent = playing
      ? "Pause"
      : audio.ended
        ? "Replay"
        : "Play";
    $("play-icon").setAttribute(
      "d",
      playing ? "M6 5h4v14H6zm8 0h4v14h-4z" : "M8 5v14l11-7z",
    );
    play.disabled = !ready || busy;
  }
  function fail(error) {
    ++seekToken;
    cancelPosition?.();
    seekResume = false;
    audio.pause();
    busy = false;
    controls();
    loading.hidden = true;
    message.textContent =
      error.message ||
      "The player could not load. Please reload and try again.";
  }
  function loop() {
    animation = 0;
    if (audio.paused || !ready || busy || document.hidden) return;
    const time = audio.currentTime;
    if (!tileCache.has(time)) {
      seekTo(time, true);
      return;
    }
    draw(time);
    tileCache.prefetch(time)?.catch(fail);
    animation = requestAnimationFrame(loop);
  }
  async function seekTo(time, resumeOverride) {
    if (!ready) return;
    const token = ++seekToken;
    cancelPosition?.();
    const resume = resumeOverride ?? (!audio.paused || seekResume);
    seekResume = resume;
    busy = true;
    audio.pause();
    controls();
    const target = clamp(time, 0, L.DURATION);
    try {
      const positioned = new Promise((resolve, reject) => {
        const clean = () => {
          audio.removeEventListener("seeked", done);
          audio.removeEventListener("error", error);
          cancelPosition = null;
        };
        const done = () => {
            clean();
            resolve();
          },
          error = () => {
            clean();
            reject(new Error("The recording could not seek to that position."));
          };
        cancelPosition = () => {
          clean();
          resolve();
        };
        audio.addEventListener("seeked", done);
        audio.addEventListener("error", error);
        audio.currentTime = target;
        if (!audio.seeking) done();
      });
      await Promise.all([tileCache.ensure(target), positioned]);
      if (token !== seekToken) return;
      busy = false;
      seekResume = false;
      draw(audio.currentTime);
      controls();
      if (resume && target < L.DURATION) await audio.play();
    } catch (error) {
      if (token === seekToken) fail(error);
    }
  }
  async function toggle() {
    if (!ready || busy) return;
    message.textContent = "";
    if (!audio.paused) {
      audio.pause();
      return;
    }
    try {
      if (audio.ended || audio.currentTime >= L.DURATION - 0.025)
        await seekTo(0, false);
      await audio.play();
    } catch (error) {
      message.textContent =
        "Playback could not start. Press Play to try again.";
      controls();
    }
  }
  play.addEventListener("click", toggle);
  $("restart").addEventListener("click", () => seekTo(0));
  seek.addEventListener("input", () => seekTo(Number(seek.value)));
  audio.addEventListener("play", () => {
    controls();
    if (!animation) animation = requestAnimationFrame(loop);
  });
  audio.addEventListener("pause", () => {
    cancelAnimationFrame(animation);
    animation = 0;
    controls();
    if (ready && !busy) draw(audio.currentTime);
  });
  audio.addEventListener("ended", () => {
    controls();
    draw(L.DURATION);
  });
  audio.addEventListener("seeked", () => {
    if (ready && !busy) draw(audio.currentTime);
  });
  audio.addEventListener("error", () =>
    fail(
      new Error(
        "The performance could not load. Reload the player to try again.",
      ),
    ),
  );
  $("volume").addEventListener("input", (e) => {
    audio.volume = Number(e.target.value);
    audio.muted = false;
    savePlayerPreferences({ volume: audio.volume, muted: audio.muted });
  });
  $("mute").addEventListener("click", () => {
    audio.muted = !audio.muted;
    savePlayerPreferences({ volume: audio.volume, muted: audio.muted });
  });
  function updateVolume() {
    const muted = audio.muted || audio.volume === 0;
    $("mute").setAttribute("aria-label", muted ? "Unmute" : "Mute");
    $("mute").title = muted ? "Unmute" : "Mute";
    $("sound-waves").style.visibility = muted ? "hidden" : "visible";
    $("volume").value = audio.muted ? 0 : audio.volume;
    $("volume").style.setProperty(
      "--progress",
      `${(audio.muted ? 0 : audio.volume) * 100}%`,
    );
  }
  audio.addEventListener("volumechange", updateVolume);
  updateVolume();
  $("fullscreen").addEventListener("click", async () => {
    try {
      if (document.fullscreenElement) await document.exitFullscreen();
      else await $("player").requestFullscreen();
    } catch {
      message.textContent = "Fullscreen is unavailable in this browser window.";
    }
  });
  document.addEventListener("fullscreenchange", () => {
    $("fullscreen").setAttribute(
      "aria-label",
      document.fullscreenElement ? "Exit fullscreen" : "Enter fullscreen",
    );
    resize();
  });
  document.addEventListener("keydown", (e) => {
    if (
      e.code === "Escape" &&
      focusedPart !== null &&
      !document.fullscreenElement
    ) {
      setFocus(null);
      return;
    }
    if (
      e.target.closest("input,button,a,summary,#piece-panel") ||
      e.ctrlKey ||
      e.metaKey ||
      e.altKey
    )
      return;
    if (e.code === "Space") {
      e.preventDefault();
      toggle();
    }
    if (e.code === "ArrowLeft" || e.code === "ArrowRight") {
      e.preventDefault();
      seekTo(audio.currentTime + (e.code === "ArrowLeft" ? -5 : 5));
    }
    if (e.code === "Home") {
      e.preventDefault();
      seekTo(0);
    }
  });
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      cancelAnimationFrame(animation);
      animation = 0;
    } else if (ready) {
      if (!audio.paused && !animation) loop();
      else if (audio.paused) draw(audio.currentTime);
    }
  });
  window.addEventListener("pagehide", (event) => {
    if (!event.persisted) {
      cancelPosition?.();
      tileCache?.dispose();
    }
  });
  new ResizeObserver(resize).observe(canvas);
  reducedMotion.addEventListener("change", () => {
    if (ready) draw(audio.currentTime);
  });

  async function init() {
    const response = await fetch(assetURL("score.json"), { cache: "no-cache" });
    if (!response.ok) throw new Error("Could not load the musical score.");
    data = await response.json();
    validateScore(data);
    L = { ...data.layout };
    $("piece-title").textContent = data.piece.work || data.piece.title;
    $("piece-composer").textContent = data.piece.composer;
    if (heightLayout) $("score-attribution").textContent =
      [...new Set([data.piece.performer, data.piece.credit_line].filter(Boolean)
        .flatMap(text => text.split(" · ")))].join(" · ");
    // The original bitmap header is replaced by responsive HTML. Crop only
    // that header; canvas coordinates and instrument hit areas stay together.
    $("player").style.setProperty("--header-crop", `${(Math.max(0, L.SCORETOP - 11) / L.W) * 100}%`);
    L.LANE ??= (L.BOTTOM - L.TOP) / data.piece.parts.length;
    L.PART_BOUNDS = preparePartBounds(L, data.piece.parts.length);
    patterns = detectPatterns(
      data.notes,
      data.piece.parts.length,
      data.piece.beats_per_bar,
    );
    data.piece.parts.forEach((p) => {
      p.rgb = p.color
        .slice(1)
        .match(/../g)
        .map((c) => parseInt(c, 16));
    });
    active = new Float64Array(data.piece.parts.length);
    hits = new Float64Array(data.piece.parts.length);
    timeline = new NoteTimeline(data.notes);
    instrumentActivity = new InstrumentActivity(data.notes, data.piece.parts.length);
    patternRenderer = new PatternRenderer(patterns, L, data.piece.parts);
    wakes = new LuminousWakes(data.notes, L, data.piece.parts);
    burst = new EnsembleBurst(patterns, L, data.piece.parts, data.piece.beats_per_bar);
    // Missing or invalid optional energy data leaves V9 playback intact.
    let energy = null;
    try {
      const response = await fetch(assetURL("energy.json"));
      if (response.ok) energy = await response.json();
    } catch { /* Atmosphere is optional. */ }
    dynamics = new DynamicsRenderer(L, energy);
    tileCache = new ScoreTiles(data.tiles, L, image);
    // Stream the human performance through the native media element. No full
    // recording fetch, duplicate Blob, or object URL is needed at startup.
    const loadAudio = () =>
      new Promise((resolve, reject) => {
        const clean = () => {
          audio.removeEventListener("loadedmetadata", done);
          audio.removeEventListener("error", error);
        };
        const done = () => {
          clean();
          resolve();
        };
        const error = () => {
          clean();
          reject(new Error("This browser could not open the recording."));
        };
        audio.addEventListener("loadedmetadata", done);
        audio.addEventListener("error", error);
        audio.preload = "metadata";
        audio.src = assetURL("performance.m4a");
        audio.load();
      });
    [back, atlases] = await Promise.all([
      image("backdrop.webp?v=piece-ui-1"),
      Promise.all(data.atlases.map(image)),
      tileCache.ensure(0),
      loadAudio(),
    ]);
    portraitFrames = preparePortraitFrames(data, atlases);
    // The height-driven view sizes its rail from one staff, even for grand
    // staves. The camera then scales everything together as room changes.
    // Prepare once; no text measurement or image processing during playback.
    if (heightLayout)
      instrumentLabelFont = `400 ${Math.min(19, L.LANE * .48)}px Arial, sans-serif`;
    portraitScales = portraitFrames.map((frames, p) => {
      if (!heightLayout) return 1;
      const [top, bottom] = L.PART_BOUNDS[p];
      const height = Math.min((bottom - top) * .66, L.LANE * 1.05);
      const width = Math.min(58, L.LANE * 1.25);
      return Math.min(1, height / frames[0].height, width / frames[0].width);
    });
    labelColors = prepareLabelColors(data);
    // Centre the visible lettering, including descenders, on the row midpoint.
    ctx.font = instrumentLabelFont;
    ctx.textBaseline = 'alphabetic';
    labelOffsets = data.piece.parts.map(part => {
      const metrics = ctx.measureText(part.name);
      return (metrics.actualBoundingBoxAscent - metrics.actualBoundingBoxDescent) / 2;
    });
    seek.max = L.DURATION;
    $("duration").textContent = timeText(Math.ceil(L.DURATION));
    ready = true;
    background = setupBackground({ canvas, layout: L, originalBackdrop: back,
      drawBackdrop,
      loadForeground: () => image("foreground.webp"),
      redraw: () => draw(audio.currentTime) });
    loading.hidden = true;
    createInstrumentRows();
    for (const id of ["seek", "restart"])
      $(id).disabled = false;
    resize();
    controls();
    // Read-only state and explicit frame/seek controls for local development
    // checks; absent from the normal player URL.
    if (new URLSearchParams(location.search).has("inspect"))
      window.__playerInspect = { data, dynamics, draw, seekTo, instrumentActivity, portraitFrames, labelColors, labelOffsets,
        visualEffects: () => ({ wakesDrawn: wakes.lastDrawn, burstsDrawn: burst.lastDrawn,
          burstRays: burst.lastRays, burstParts: [...burst.lastParts] }),
        burstTimes: burst.events.map(e => e.start + L.LEAD),
        prepare: time => tileCache.ensure(time),
        caches: () => ({ tiles: tileCache.images.size, pending: tileCache.pending.size,
          particles: patternRenderer.particleCache.size, glows: 2 }) };
  }
  init().catch((error) => {
    if (location.protocol === "file:")
      error = new Error(
        "Open this folder through the included local server. See README.md for the one-line command.",
      );
    fail(error);
  });
})();
