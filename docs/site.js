{
  const S = window.SPRITES, TEXTS = window.TEXTS;
  const $ = (id) => document.getElementById(id);
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const FRAME = 75, GRAVITY = 3200, MAX_THROW = 2600, HARD_LANDING = 1900;      // the same numbers as in pet.py
  const store = {
    get(key) { try { return localStorage.getItem(key); } catch { return null; } },
    set(key, value) { try { localStorage.setItem(key, value); } catch { /* private mode */ } },
  };

  // --- language ---------------------------------------------------------------

  const english = {};
  for (const el of document.querySelectorAll("[data-t]")) english[el.dataset.t] = el.textContent;
  Object.assign(TEXTS.en, { ...english, ...TEXTS.en });
  const spoken = (navigator.languages || [navigator.language || "en"]).map((l) => ({ ru: "ru", uk: "ua", en: "en" })[l.slice(0, 2)]).find(Boolean);
  const asked = new URLSearchParams(location.search).get("lang") || store.get("lang");
  let lang = TEXTS[asked] ? asked : spoken || "en";
  const t = (key) => TEXTS[lang][key] ?? TEXTS.en[key];

  // --- drawing ----------------------------------------------------------------

  const sheet = new Image();
  const dyed = {};
  const look = { hat: "none", color: "orange" };

  function rgb(hex) { return [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16)); }

  /** The sheet is drawn in orange: other colors swap the four shades of the body. */
  function sheetIn(color) {
    if (color === "orange") return sheet;
    if (!dyed[color]) {
      const c = document.createElement("canvas");
      c.width = sheet.naturalWidth; c.height = sheet.naturalHeight;
      const g = c.getContext("2d", { willReadFrequently: true });
      g.drawImage(sheet, 0, 0);
      const image = g.getImageData(0, 0, c.width, c.height), px = new Uint32Array(image.data.buffer);
      const pack = ([r, gr, b]) => (255 << 24 | b << 16 | gr << 8 | r) >>> 0;
      const swap = new Map(S.palettes.orange.map((from, i) => [pack(rgb(from)), pack(rgb(S.palettes[color][i]))]));
      for (let i = 0; i < px.length; i++) if (px[i]) { const to = swap.get(px[i]); if (to) px[i] = to; }
      g.putImageData(image, 0, 0);
      dyed[color] = c;
    }
    return dyed[color];
  }

  function paint(canvas, scene, frame, hat = "none", color = "orange") {
    const key = [scene, frame, hat, color].join();
    if (canvas.drawn === key) return;
    canvas.drawn = key;
    const g = canvas.getContext("2d");
    g.clearRect(0, 0, S.w, S.h);
    const put = (source, n, dx, dy) => g.drawImage(source, n % S.columns * S.w, Math.floor(n / S.columns) * S.h, S.w, S.h, dx, dy, S.w, S.h);
    const [tile, cx, top, eyes] = S.scenes[scene][frame];
    put(sheetIn(color), tile, 0, 0);
    // hats were drawn for a head at 44, 40 with eyes at 46
    if (hat !== "none") put(sheet, S.hats[hat], cx - 44, hat === "glasses" ? eyes - 46 : top - 40);
  }

  /** Standing still has no timeline: the frame depends on where the mouse is. */
  function waiting(i, dx, dy) {
    const far = Math.max(Math.hypot(dx, dy), 1), near = Math.min(far / 100, 1);
    const ex = Math.round(dx / far * 1.5 * near * 2), ey = Math.round(dy / far * near * 2);
    return ((ey + 2) * 7 + ex + 3) * 2 + (i % 47 === 30 || i % 47 === 31 ? 1 : 0);
  }
  const frameOf = (scene, i) => i % S.scenes[scene].length;

  // --- small actors: the cast, the footer, the mirror ---------------------------

  const actors = [];
  const watcher = new IntersectionObserver((entries) => { for (const e of entries) e.target.visible = e.isIntersecting; }, { rootMargin: "80px" });
  const STILL = { commit: 30, push: 24, failed: 60, done: 6, tired: 20 };       // a telling frame when nothing moves

  function actor(canvas, scene, wear) {
    actors.push({ canvas, scene, wear });
    watcher.observe(canvas);
  }
  for (const li of document.querySelectorAll("#cast li")) {
    const canvas = document.createElement("canvas");
    canvas.width = S.w; canvas.height = S.h; canvas.setAttribute("aria-hidden", "true");
    li.prepend(canvas);
    actor(canvas, li.dataset.scene, () => [li.dataset.hat]);
  }
  for (const canvas of document.querySelectorAll("canvas[data-scene]")) actor(canvas, canvas.dataset.scene, () => []);

  // --- wardrobe -----------------------------------------------------------------

  const mouse = { x: innerWidth / 2, y: 0 };
  addEventListener("pointermove", (e) => { mouse.x = e.clientX; mouse.y = e.clientY; }, { passive: true });

  const hats = ["none", ...Object.keys(S.levels), "nightcap", "hardhat"];
  for (const hat of hats) {
    const b = document.createElement("button"), c = document.createElement("canvas");
    b.type = "button"; b.dataset.hat = hat; c.width = 48; c.height = 36;
    b.append(c); $("rack").append(b);
    b.onclick = () => { look.hat = hat; dress(); };
  }
  for (const [color, [body, shade]] of Object.entries(S.palettes)) {
    const b = document.createElement("button");
    b.type = "button"; b.dataset.color = color; b.style.cssText = `--c:${body};--s:${shade}`;
    $("dyes").append(b);
    b.onclick = () => { look.color = color; dress(); };
  }

  function drawRack() {
    for (const b of $("rack").children) {
      const g = b.firstChild.getContext("2d"), n = S.hats[b.dataset.hat];
      if (n === undefined) {                    // no hat: a plain cross
        g.fillStyle = "#fbf3e4";
        for (let i = 0; i < 6; i++) { g.fillRect(15 + i * 3, 9 + i * 3, 3, 3); g.fillRect(30 - i * 3, 9 + i * 3, 3, 3); }
      } else g.drawImage(sheet, n % S.columns * S.w + 21, Math.floor(n / S.columns) * S.h + 20, 48, 36, 0, 0, 48, 36);
    }
  }

  function dress() {
    for (const b of $("rack").children) { b.setAttribute("aria-pressed", b.dataset.hat === look.hat); b.setAttribute("aria-label", t(b.dataset.hat)); b.title = t(b.dataset.hat); }
    for (const b of $("dyes").children) { b.setAttribute("aria-pressed", b.dataset.color === look.color); b.setAttribute("aria-label", t(b.dataset.color)); b.title = t(b.dataset.color); }
    const level = S.levels[look.hat];
    $("hatName").textContent = t(look.hat);
    $("hatHow").textContent = level === undefined ? t("how_" + look.hat) : level === 1 ? t("how_start") : t("how_level").replace("{}", level);
  }

  // --- the session in the window --------------------------------------------------

  const SESSION = [
    ["think", () => t("s_think"), 2600, "#d97757"],
    ["read", () => "Read settings.tsx, theme.ts", 2800, "#4c74c4"],
    ["code", () => "Edit theme.ts  +38 −4", 3600, "#2f9e8b"],
    ["run", () => "npm test", 3000, "#c98a1b"],
    ["commit", () => 'git commit -m "Add dark mode"', 3300, "#2f9e8b"],
    ["push", () => "git push", 4500, "#d64550"],
    ["done", () => t("s_done"), 5200, "#2f9e8b"],
    ["wait", null, 2600],
  ];
  let step = -1, stepEnds = 0, paused = calm;

  function write(text, color, mine) {
    const li = document.createElement("li");
    li.textContent = text;
    if (mine) li.className = "you"; else li.style.setProperty("--c", color);
    $("log").append(li);
  }
  function restart() { $("log").replaceChildren(); write(t("prompt"), "", true); }
  function advance(now) {
    step = (step + 1) % SESSION.length;
    if (step === 0) restart();
    const [, line, ms, color] = SESSION[step];
    if (line) write(line(), color);
    stepEnds = now + ms;
    if (pet.act === null) pet.since = now;
    if (step === 0 && pet.perch === null && !pet.air && !pet.grab) pet.jumpTo($("session"));
    $("status").textContent = t(SESSION[step][0]);
  }
  function rewrite() {                          // the language changed: the same lines again
    restart();
    for (let i = 0; i <= step; i++) if (SESSION[i][1]) write(SESSION[i][1](), SESSION[i][3]);
    $("status").textContent = t(SESSION[Math.max(step, 0)][0]);
  }
  $("pause").onclick = () => { paused = !paused; stepEnds = performance.now() + 1200; pauseLabel(); };
  const pauseLabel = () => { $("pause").textContent = t(paused ? "play" : "pause"); };

  // --- the pet ----------------------------------------------------------------------

  const desk = document.querySelector(".desktop");
  const pet = {
    el: $("pet"), x: 0, y: -400, vx: 0, vy: 0, w: 176, h: 168, air: true, jumping: false, perch: null, offset: 0,
    grab: null, dragging: false, trail: [], act: null, actEnds: 0, since: 0, scene: "fly",

    measure() { this.w = this.el.offsetWidth; this.h = this.el.offsetHeight; },
    floor() { return desk.clientHeight - 48; },
    box(el) { const a = el.getBoundingClientRect(), b = desk.getBoundingClientRect(); return { left: a.left - b.left, right: a.right - b.left, top: a.top - b.top }; },
    play(act, ms, now) { this.act = act; this.actEnds = now + ms; },

    place(el) {
      const box = this.box(el);
      this.air = false; this.vx = this.vy = 0; this.perch = el;
      this.x = box.right - this.w * 1.25; this.y = box.top - this.h; this.offset = this.x - box.left;
    },
    jumpTo(el) {
      const box = this.box(el), feet = this.y + this.h;
      const rise = Math.max(feet - box.top, 0) + this.h * 0.35, up = Math.sqrt(2 * GRAVITY * rise);
      const time = up / GRAVITY + Math.sqrt(2 * (rise - (feet - box.top)) / GRAVITY);
      const to = Math.min(Math.max(this.x + this.w / 2, box.left + this.w * 0.6), box.right - this.w * 0.6);
      this.vx = (to - this.x - this.w / 2) / time; this.vy = -up; this.air = this.jumping = true; this.perch = null;
    },
    move(dt, now) {
      if (this.perch) {                         // ride along with the window
        const box = this.box(this.perch);
        this.x = box.left + this.offset; this.y = box.top - this.h;
        return;
      }
      const floor = this.floor(), side = this.w * 0.3;
      if (!this.air) { this.y = floor - this.h; this.x = Math.min(Math.max(this.x, -side), desk.clientWidth - this.w + side); return; }
      const feet = this.y + this.h;
      this.vy += GRAVITY * dt; this.x += this.vx * dt; this.y += this.vy * dt;
      if (this.x < -side) { this.x = -side; this.vx *= -0.6; }
      if (this.x > desk.clientWidth - this.w + side) { this.x = desk.clientWidth - this.w + side; this.vx *= -0.6; }
      if (this.vy <= 0) return;
      const box = this.box($("session")), middle = this.x + this.w / 2;
      const onto = feet <= box.top + 2 && middle > box.left && middle < box.right ? $("session") : null;
      const ground = onto ? box.top : floor;
      if (this.y + this.h < ground) return;
      const speed = this.vy;
      this.y = ground - this.h;
      if (speed > 900 && !this.jumping) {
        this.vy = -speed * 0.35; this.vx *= 0.6;
        if (speed > HARD_LANDING) this.play("dizzy", 3000, now);
        return;
      }
      this.air = this.jumping = false; this.vx = this.vy = 0; this.perch = onto; this.offset = this.x - box.left;
      if (!this.act) this.play("land", 350, now);
    },
    pick(now) {
      if (this.act && now > this.actEnds) { this.act = null; this.since = now; }
      if (this.dragging) return "held";
      if (this.air) return this.jumping ? "jump" : "fly";
      return this.act || SESSION[Math.max(step, 0)][0];
    },
    draw(now) {
      const scene = this.pick(now);
      if (scene !== this.scene) { this.scene = scene; this.since = now; }
      // a frame can be stamped earlier than the click or the load that started the scene
      const i = Math.max(0, Math.floor((now - this.since) / FRAME)), rect = this.el.getBoundingClientRect();
      const frame = calm && STILL[scene] ? STILL[scene] : scene === "wait" ? waiting(i, mouse.x - rect.left - this.w / 2, mouse.y - rect.top - this.h * 0.7)
        : scene === "land" ? Math.min(i, 4) : frameOf(scene, i);
      paint(this.el, scene, frame, look.hat, look.color);
      this.el.style.transform = `translate(${Math.round(this.x)}px,${Math.round(this.y)}px)`;
      this.talk(scene);
    },
    talk(scene) {
      const bubble = $("bubble"), lines = { done: [t("done"), t("chat")], held: [t("held")], dizzy: [t("dizzy")], love: [t("love")] }[scene];
      bubble.hidden = !lines;
      if (!lines) return;
      if (bubble.firstChild.textContent !== lines[0]) bubble.firstChild.textContent = lines[0];
      bubble.lastChild.textContent = lines[1] || "";
      const up = ["done", "love"].includes(scene) ? 0 : 0.2;
      const x = Math.min(Math.max(this.x + this.w / 2 - bubble.offsetWidth / 2, 8), desk.clientWidth - bubble.offsetWidth - 8);
      bubble.style.transform = `translate(${Math.round(x)}px,${Math.round(Math.max(this.y + this.h * up - bubble.offsetHeight, 8))}px)`;
    },
    /** Only the body catches the mouse, the empty space around it does not. */
    hit(e) {
      const r = this.el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      return x > 0.22 && x < 0.78 && y > 0.38 && y < 1.02;
    },
  };

  desk.addEventListener("pointerdown", (e) => {
    if (e.button || !pet.hit(e)) return;
    e.preventDefault();
    pet.grab = { dx: e.clientX - pet.x, dy: e.clientY - pet.y, x: e.clientX, y: e.clientY, id: e.pointerId };
    pet.trail = [[performance.now(), e.clientX, e.clientY]];
    desk.setPointerCapture(e.pointerId);
  });
  // a finger on the pet must drag the pet, not the page
  desk.addEventListener("touchstart", (e) => { if (pet.hit(e.touches[0])) e.preventDefault(); }, { passive: false });
  desk.addEventListener("pointermove", (e) => {
    if (!pet.grab) { desk.style.cursor = e.pointerType === "mouse" && pet.hit(e) ? "grab" : ""; return; }
    if (e.pointerId !== pet.grab.id) return;
    if (Math.abs(e.clientX - pet.grab.x) + Math.abs(e.clientY - pet.grab.y) > 6) pet.dragging = true;
    if (!pet.dragging) return;
    const now = performance.now();
    desk.style.cursor = "grabbing";
    pet.x = e.clientX - pet.grab.dx; pet.y = e.clientY - pet.grab.dy; pet.perch = pet.act = null;
    pet.trail = [...pet.trail.filter((p) => now - p[0] < 100), [now, e.clientX, e.clientY]];
  });
  function letGo(e) {
    if (!pet.grab || e.pointerId !== pet.grab.id) return;
    const now = performance.now();
    if (pet.dragging) {
      const [t0, x0, y0] = pet.trail.find((p) => now - p[0] < 120) || [now, e.clientX, e.clientY], dt = Math.max((now - t0) / 1000, 0.03);
      const clamp = (v) => Math.max(-MAX_THROW, Math.min(MAX_THROW, v));
      pet.vx = clamp((e.clientX - x0) / dt); pet.vy = clamp((e.clientY - y0) / dt);
      pet.air = true; pet.jumping = false;
    } else if (e.type === "pointerup") pet.play("love", 2200, now);
    pet.grab = null; pet.dragging = false; desk.style.cursor = "";
  }
  desk.addEventListener("pointerup", letGo);
  desk.addEventListener("pointercancel", letGo);
  desk.addEventListener("dblclick", (e) => { if (pet.hit(e)) pet.play("dance", 6000, performance.now()); });

  // the window can be dragged by its title, with the pet on top
  const win = { x: 0, y: 0, from: null };
  $("grip").addEventListener("pointerdown", (e) => {
    if (e.pointerType !== "mouse" || e.button || e.target.closest("button") || pet.hit(e)) return;
    const r = $("session").getBoundingClientRect(), d = desk.getBoundingClientRect();
    win.from = { x: e.clientX - win.x, y: e.clientY - win.y, min: [win.x + d.left - r.left, win.y + d.top - r.top + 120], max: [win.x + d.right - r.right, win.y + d.bottom - r.bottom - 48] };
    $("grip").setPointerCapture(e.pointerId);
  });
  $("grip").addEventListener("pointermove", (e) => {
    if (!win.from) return;
    const put = (v, i) => Math.max(win.from.min[i], Math.min(Math.max(win.from.max[i], win.from.min[i]), v));
    win.x = put(e.clientX - win.from.x, 0); win.y = put(e.clientY - win.from.y, 1);
    $("session").style.transform = `translate(${win.x}px,${win.y}px)`;
  });
  for (const end of ["pointerup", "pointercancel"]) $("grip").addEventListener(end, () => { win.from = null; });

  // --- wallpaper: stepped hills ---------------------------------------------------------

  function wallpaper() {
    const W = desk.clientWidth, H = Math.round(desk.clientHeight * 0.62), cell = 12;
    const svg = document.querySelector(".wallpaper");
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    svg.innerHTML = [["#1e807a", 0.16, 0.0042, 0.13, 1], ["#125a56", 0.42, 0.0065, 0.1, 4], ["#0d4645", 0.66, 0.009, 0.07, 2]].map(([color, base, f, amp, seed]) => {
      let d = `M0 ${H}`;
      for (let x = 0; x < W + cell; x += cell * 2) {
        const y = (base + amp * (Math.sin(x * f + seed) + 0.5 * Math.sin(x * f * 2.7 + seed * 3))) * H;
        d += `V${Math.round(y / cell) * cell}H${x + cell * 2}`;
      }
      return `<path fill="${color}" d="${d}V${H}Z"/>`;
    }).join("");
  }

  // --- start -------------------------------------------------------------------------------

  function speak(next) {
    lang = next;
    document.documentElement.lang = lang === "ua" ? "uk" : lang;
    for (const el of document.querySelectorAll("[data-t]")) el.textContent = t(el.dataset.t);
    for (const el of document.querySelectorAll("[data-label]")) el.setAttribute("aria-label", t(el.dataset.label));
    for (const b of document.querySelectorAll("[data-lang]")) b.setAttribute("aria-pressed", b.dataset.lang === lang);
    const os = /Windows/.test(navigator.userAgent) ? "win" : /Macintosh/.test(navigator.userAgent) && navigator.maxTouchPoints < 2 ? "mac" : null;
    if (os) $("get").textContent = t("get_" + os);
    if (os === "win") { const exe = document.querySelector("[data-os=win]"); $("get").href = exe.href; exe.className = "mine"; }
    pauseLabel(); rewrite(); dress();
  }
  for (const b of document.querySelectorAll("[data-lang]")) b.onclick = () => { store.set("lang", b.dataset.lang); speak(b.dataset.lang); };

  let last = performance.now(), deskVisible = true;
  new IntersectionObserver(([e]) => { deskVisible = e.isIntersecting; }).observe(desk);

  function tick(now) {
    const dt = Math.min((now - last) / 1000, 0.05);
    last = now;
    if (deskVisible) {
      if (!paused && now > stepEnds && !pet.grab) advance(now);
      if (!pet.dragging) pet.move(dt, now);
      pet.draw(now);
    }
    const i = calm ? 0 : Math.floor(now / FRAME);
    for (const a of actors) if (a.canvas.visible) paint(a.canvas, a.scene, calm && STILL[a.scene] ? STILL[a.scene] : frameOf(a.scene, i), ...a.wear());
    const model = $("model");
    if (model.visible) {
      const r = model.getBoundingClientRect();
      paint(model, "wait", waiting(i, (mouse.x - r.left - r.width / 2) / 2, (mouse.y - r.top - r.height * 0.7) / 2), look.hat, look.color);
    }
    requestAnimationFrame(tick);
  }

  const clock = () => { $("clock").textContent = new Date().toLocaleTimeString(document.documentElement.lang, { hour: "2-digit", minute: "2-digit" }); };
  new ResizeObserver(() => { pet.measure(); wallpaper(); }).observe(desk);
  sheet.onload = () => {
    const day = new Date(), md = (day.getMonth() + 1) * 100 + day.getDate();
    if (md >= 1215 || md <= 110) look.hat = "santa";        // dressed for the season, like the real one
    watcher.observe($("model"));
    drawRack(); speak(lang); clock(); setInterval(clock, 10000);
    pet.measure(); pet.place($("session"));
    if (calm) { step = 2; rewrite(); } else {               // drops in from above
      pet.y = -pet.h; pet.perch = null; pet.air = true;
      advance(performance.now());
    }
    requestAnimationFrame(tick);
  };
  sheet.src = "sprites.png";
}
