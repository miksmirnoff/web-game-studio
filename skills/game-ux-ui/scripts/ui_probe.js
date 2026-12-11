/*
 * ui_probe.js — in-page measurement of one game screen, for role-based UI audits.
 *
 * Purpose:  Measures what a size/overlap/contrast audit misses: the ROLE of every element
 *           and whether its shape matches that role. Also measures geometry, text volume,
 *           letter case, contrast, tap targets, truncation, outbound links near primary
 *           buttons and the first keyboard focus. Returns one JSON object; changes nothing.
 *
 * Usage:    Evaluate the whole file as an expression in the page, e.g. in Playwright:
 *             const probe = await page.evaluate(fs.readFileSync("ui_probe.js", "utf8"));
 *           scripts/ui_probe.mjs does this per screen and viewport. game-testing's
 *           viewport_walk.mjs does not inject page scripts; any other Playwright script can
 *           evaluate this file the same way. Optional input: window.__uiProbeOptions =
 *           { screen: "title", maxElements: 400 } set before evaluation.
 *
 * Roles:    Read from data attributes the build adds (contract written in design/ui-spec.md):
 *             data-ui-id="title.start"  data-ui-role="button|heading|label|status|selected|decor"
 *             data-ui-rank="primary|secondary|service|destructive"   (buttons only)
 *             data-ui-case="exempt"     (logo wordmark, brand spelling, whole sentences)
 *           Elements without data-ui-role get a guessed role (roleSource "guess").
 *           Canvas-drawn UI is invisible to the DOM: if window.__game.state().ui is an array
 *           of { id, role, rank, text, x, y, w, h } in CSS px, those entries are merged
 *           (roleSource "state"); otherwise canvas screens are judged by eye from screenshots.
 *
 * Output:   { probe: "ui_probe/1", screen, url, viewport{w,h,dpr}, pointer, hover, elements[],
 *             words, smallestFontPx, firstFocus, canvasArea, notes[] }
 * Deps:     none (plain browser JavaScript, any engine). No network, no storage writes.
 */
(() => {
  const opts = (typeof window !== "undefined" && window.__uiProbeOptions) || {};
  const maxElements = opts.maxElements || 400;
  const W = window.innerWidth, H = window.innerHeight;
  const notes = [];

  const ROLES = new Set(["button", "heading", "label", "status", "selected", "decor"]);
  const RANKS = new Set(["primary", "secondary", "service", "destructive"]);
  const WORD = /[\p{L}\p{N}][\p{L}\p{N}'’-]*/gu;

  function visible(el) {
    const cs = getComputedStyle(el);
    if (cs.display === "none" || cs.visibility === "hidden" || Number(cs.opacity) === 0) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  }
  function parseColor(s) {
    const m = s && s.match(/rgba?\(([^)]+)\)/);
    if (!m) return null;
    const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number);
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  }
  function lum(c) {
    const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(c.r) + 0.7152 * f(c.g) + 0.0722 * f(c.b);
  }
  function contrast(a, b) {
    const x = lum(a), y = lum(b);
    return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05);
  }
  // Effective background: first opaque ancestor color; unknown if an image or canvas lies behind.
  function effectiveBg(el) {
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.backgroundImage && cs.backgroundImage !== "none") return null;
      const c = parseColor(cs.backgroundColor);
      if (c && c.a >= 0.99) return c;
      if (c && c.a > 0.01) return null; // translucent layer over unknown content
    }
    // Something drawn behind the element (canvas, video, image) makes the background unknown.
    const r = el.getBoundingClientRect();
    const stack = document.elementsFromPoint ? document.elementsFromPoint(r.x + r.width / 2, r.y + r.height / 2) : [];
    if (stack.some((n) => /^(CANVAS|VIDEO|IMG|SVG)$/i.test(n.tagName))) return null;
    return { r: 255, g: 255, b: 255, a: 1 };
  }
  function ownText(el) {
    let t = "";
    for (const n of el.childNodes) if (n.nodeType === 3) t += n.nodeValue;
    return t.replace(/\s+/g, " ").trim();
  }
  function caseOf(text, transform) {
    if (transform === "uppercase") return "upper";
    if (transform === "lowercase") return "lower";
    const letters = text.replace(/[^\p{L}]/gu, "");
    if (letters.length < 2) return "none";
    if (letters === letters.toUpperCase() && letters !== letters.toLowerCase()) return "upper";
    if (transform === "capitalize") return "title";
    const words = text.split(/\s+/).filter((w) => /\p{L}/u.test(w));
    if (words.length >= 2 && words.every((w) => { const c = w.replace(/^[^\p{L}]+/u, "")[0]; return c && c === c.toUpperCase(); })) return "title";
    return "sentence";
  }
  function shapeOf(el, cs) {
    const bg = parseColor(cs.backgroundColor);
    const bw = parseFloat(cs.borderTopWidth) || 0;
    const shadow = cs.boxShadow && cs.boxShadow !== "none";
    const hasImg = cs.backgroundImage && cs.backgroundImage !== "none";
    const parentBg = el.parentElement ? parseColor(getComputedStyle(el.parentElement).backgroundColor) : null;
    const bgDiffers = bg && bg.a > 0.05 && (!parentBg || parentBg.a < 0.05 ||
      Math.abs(bg.r - parentBg.r) + Math.abs(bg.g - parentBg.g) + Math.abs(bg.b - parentBg.b) > 24);
    const slab = !!(bgDiffers || bw >= 1 || shadow || hasImg);
    if (!slab) return { slab: false, signature: "flat" };
    const radius = Math.round(parseFloat(cs.borderTopLeftRadius) || 0);
    const sig = [bg && bg.a > 0.05 ? `rgb(${bg.r},${bg.g},${bg.b})` : "none", bw ? `${bw}px ${cs.borderTopColor}` : "0",
      `r${Math.min(radius, 999)}`, shadow ? "shadow" : "flat", hasImg ? "img" : ""].join("|");
    return { slab: true, signature: sig };
  }
  function guessRole(el) {
    const tag = el.tagName.toLowerCase();
    if (tag === "button" || el.getAttribute("role") === "button" || (tag === "a" && el.hasAttribute("href")) ||
        tag === "select" || (tag === "input" && !/^(hidden|text|search|email|number|password)$/i.test(el.type || ""))) return "button";
    if (/^h[1-6]$/.test(tag) || el.getAttribute("role") === "heading") return "heading";
    if (el.getAttribute("aria-selected") === "true" || el.getAttribute("aria-pressed") === "true") return "selected";
    return "label";
  }

  const candidates = new Set();
  document.querySelectorAll("[data-ui-role],button,a[href],[role=button],input,select,textarea,h1,h2,h3,h4,h5,h6").forEach((e) => candidates.add(e));
  const walker = document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT);
  let words = 0;
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const t = n.nodeValue.trim();
    if (!t || !n.parentElement) continue;
    const p = n.parentElement;
    if (/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE)$/.test(p.tagName) || !visible(p)) continue;
    const r = p.getBoundingClientRect();
    if (r.right <= 0 || r.bottom <= 0 || r.left >= W || r.top >= H) continue;
    words += (t.match(WORD) || []).length;
    // the nearest ancestor that is already a candidate owns this text; otherwise the parent does
    const owner = p.closest("[data-ui-role],button,a[href],[role=button],h1,h2,h3,h4,h5,h6");
    candidates.add(owner || p);
  }

  const elements = [];
  let idx = 0, smallest = null;
  for (const el of candidates) {
    if (elements.length >= maxElements) { notes.push(`stopped at ${maxElements} elements`); break; }
    if (!visible(el)) continue;
    // skip a plain label whose text already belongs to a candidate ancestor
    if (!el.hasAttribute("data-ui-role") && el.parentElement && el.parentElement.closest("[data-ui-role],button,a[href],[role=button]") && guessRole(el) === "label") continue;
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    const text = (el.matches("button,a,[role=button],[data-ui-role],h1,h2,h3,h4,h5,h6") ? (el.innerText || el.value || el.getAttribute("aria-label") || "") : ownText(el)).replace(/\s+/g, " ").trim();
    let role = el.getAttribute("data-ui-role");
    let roleSource = "attr";
    if (!role || !ROLES.has(role)) { if (role) notes.push(`unknown role "${role}" on ${el.tagName}`); role = guessRole(el); roleSource = "guess"; }
    const rank = el.getAttribute("data-ui-rank");
    const fontPx = parseFloat(cs.fontSize) || null;
    if (text && fontPx && (smallest === null || fontPx < smallest)) smallest = fontPx;
    const fg = parseColor(cs.color), bg = effectiveBg(el);
    const shape = shapeOf(el, cs);
    const cx = r.x + r.width / 2, cy = r.y + r.height / 2;
    let coveredBy = null;
    if (cx >= 0 && cy >= 0 && cx < W && cy < H) {
      const top = document.elementFromPoint(cx, cy);
      if (top && top !== el && !el.contains(top) && !top.contains(el)) coveredBy = top.getAttribute("data-ui-id") || top.id || top.tagName.toLowerCase();
    }
    const truncated = text.length > 0 && (
      (cs.textOverflow === "ellipsis" && el.scrollWidth > el.clientWidth + 1) ||
      ((cs.webkitLineClamp && cs.webkitLineClamp !== "none") && el.scrollHeight > el.clientHeight + 1) ||
      /…$|\.\.\.$/.test(text));
    const href = el.tagName === "A" ? el.getAttribute("href") : null;
    elements.push({
      id: el.getAttribute("data-ui-id") || el.id || `${el.tagName.toLowerCase()}#${idx}`,
      tag: el.tagName.toLowerCase(), role, roleSource, rank: rank && RANKS.has(rank) ? rank : (rank ? `invalid:${rank}` : null),
      text: text.slice(0, 200), words: (text.match(WORD) || []).length,
      box: { x: +r.x.toFixed(2), y: +r.y.toFixed(2), w: +r.width.toFixed(2), h: +r.height.toFixed(2) },
      fontPx, fontWeight: Number(cs.fontWeight) || 400, textTransform: cs.textTransform,
      renderedCase: text ? caseOf(text, cs.textTransform) : "none", caseExempt: el.getAttribute("data-ui-case") === "exempt",
      contrast: fg && bg ? +contrast(fg, bg).toFixed(2) : null,
      slab: shape.slab, shape: shape.signature, cursorPointer: cs.cursor === "pointer",
      isLink: !!href, external: !!href && /^https?:/i.test(href) && !href.startsWith(location.origin),
      offWindow: r.left < -0.5 || r.top < -0.5 || r.right > W + 0.5 || r.bottom > H + 0.5,
      coveredBy, truncated,
    });
    idx++;
  }

  // Canvas-drawn UI reported by the game itself (optional hook).
  try {
    const st = window.__game && typeof window.__game.state === "function" ? window.__game.state() : null;
    if (st && Array.isArray(st.ui)) {
      for (const u of st.ui) {
        elements.push({ id: String(u.id), tag: "canvas", role: ROLES.has(u.role) ? u.role : "label", roleSource: "state",
          rank: RANKS.has(u.rank) ? u.rank : null, text: String(u.text || ""), words: (String(u.text || "").match(WORD) || []).length,
          box: { x: u.x, y: u.y, w: u.w, h: u.h }, fontPx: u.fontPx || null, fontWeight: 400, textTransform: "none",
          renderedCase: u.text ? caseOf(String(u.text), "none") : "none", caseExempt: !!u.caseExempt, contrast: null,
          slab: !!u.slab, shape: u.shape || (u.slab ? "canvas-slab" : "flat"), cursorPointer: false, isLink: !!u.href,
          external: !!u.href, offWindow: u.x < 0 || u.y < 0 || u.x + u.w > W || u.y + u.h > H, coveredBy: null, truncated: !!u.truncated });
        words += (String(u.text || "").match(WORD) || []).length;
        if (u.text && u.fontPx && (smallest === null || u.fontPx < smallest)) smallest = u.fontPx;
      }
    }
  } catch (e) { notes.push(`__game.state() failed: ${e && e.message}`); }

  // Nearest neighbor gap between interactive elements (buttons), edge to edge.
  const inter = elements.filter((e) => e.role === "button");
  for (const a of inter) {
    let best = null;
    for (const b of inter) {
      if (a === b) continue;
      const dx = Math.max(0, Math.max(a.box.x, b.box.x) - Math.min(a.box.x + a.box.w, b.box.x + b.box.w));
      const dy = Math.max(0, Math.max(a.box.y, b.box.y) - Math.min(a.box.y + a.box.h, b.box.y + b.box.h));
      const gap = Math.hypot(dx, dy);
      if (!best || gap < best.gap) best = { id: b.id, gap: +gap.toFixed(2), primary: b.rank === "primary" };
    }
    a.nearest = best;
    if (a.isLink) {
      let clear = null;
      for (const b of inter) {
        if (b === a || b.rank !== "primary") continue;
        const dx = Math.max(0, Math.max(a.box.x, b.box.x) - Math.min(a.box.x + a.box.w, b.box.x + b.box.w));
        const dy = Math.max(0, Math.max(a.box.y, b.box.y) - Math.min(a.box.y + a.box.h, b.box.y + b.box.h));
        const g = Math.hypot(dx, dy);
        if (clear === null || g < clear) clear = g;
      }
      a.clearanceToPrimary = clear === null ? null : +clear.toFixed(2);
    }
  }

  // First keyboard focus: positive tabindex first (ascending), then document order.
  const focusables = [...document.querySelectorAll("a[href],button,input,select,textarea,[tabindex]")]
    .filter((e) => !e.disabled && e.tabIndex >= 0 && visible(e));
  focusables.sort((a, b) => (a.tabIndex > 0 ? a.tabIndex : 1e9) - (b.tabIndex > 0 ? b.tabIndex : 1e9));
  const ff = focusables[0];
  const firstFocus = ff ? (ff.getAttribute("data-ui-id") || ff.id || ff.tagName.toLowerCase()) : null;

  let canvasArea = 0;
  document.querySelectorAll("canvas").forEach((c) => { if (visible(c)) { const r = c.getBoundingClientRect(); canvasArea += r.width * r.height; } });

  const mm = (q) => (window.matchMedia ? window.matchMedia(q).matches : false);
  return {
    probe: "ui_probe/1", screen: opts.screen || null, url: location.href,
    viewport: { w: W, h: H, dpr: window.devicePixelRatio || 1 },
    pointer: mm("(pointer: coarse)") ? "coarse" : "fine", hover: mm("(hover: hover)"),
    reducedMotion: mm("(prefers-reduced-motion: reduce)"),
    labelCaseVar: getComputedStyle(document.documentElement).getPropertyValue("--label-case").trim() || null,
    elements, words, smallestFontPx: smallest, firstFocus,
    canvasArea: +(canvasArea / (W * H)).toFixed(3), notes,
  };
})();
