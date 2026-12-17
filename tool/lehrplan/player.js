// Player der Lehrplan-Kurationsseite: Schlagzeug-Samples (Synth als Ersatz) + Klick über WebAudio.
// Eine Wiedergabe zur Zeit; ■ und jeder neue ▶ stoppen zuerst. Tempo gilt ab dem nächsten Durchlauf.
(function () {
  'use strict';
  const TAKT = 96; // Ticks je 4/4-Takt (24 je Viertel)
  let ctx = null, noise = null, timer = null, cur = null, bus = null, limiter = null, startNr = 0;
  const PROBEN = {}; // stimme -> [leise, mittel, laut] AudioBuffer (aus <script id="klaenge">)
  let probenLaden = null, offeneHH = null;

  function audio() {
    if (!ctx) {
      ctx = new (window.AudioContext || window.webkitAudioContext)();
      noise = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
      const d = noise.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
      limiter = ctx.createDynamicsCompressor(); // viele gleichzeitige Samples dürfen nicht übersteuern
      limiter.threshold.value = -6; limiter.knee.value = 3; limiter.ratio.value = 12;
      limiter.attack.value = 0.002; limiter.release.value = 0.12;
      limiter.connect(ctx.destination);
    }
    if (ctx.state === 'suspended') ctx.resume();
    return ctx;
  }

  // Jeder Klang hängt am Bus der laufenden Wiedergabe; stop() trennt den Bus ab.
  function env(out, t, vol, decay) {
    const g = ctx.createGain();
    g.gain.setValueAtTime(vol, t);
    g.gain.exponentialRampToValueAtTime(0.001, t + decay);
    g.connect(out);
    return g;
  }
  function tone(out, t, type, f0, f1, vol, decay) {
    const o = ctx.createOscillator();
    o.type = type;
    o.frequency.setValueAtTime(f0, t);
    if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t + decay * 0.6);
    o.connect(env(out, t, vol, decay));
    o.start(t); o.stop(t + decay + 0.05);
  }
  function hiss(out, t, filt, freq, vol, decay) {
    const s = ctx.createBufferSource();
    s.buffer = noise;
    const f = ctx.createBiquadFilter();
    f.type = filt; f.frequency.value = freq;
    s.connect(f); f.connect(env(out, t, vol, decay));
    s.start(t); s.stop(t + decay + 0.05);
  }

  const KLANG = {
    BD: (o, t, v) => tone(o, t, 'sine', 150, 45, v * 1.2, 0.35),
    SN: (o, t, v) => { hiss(o, t, 'highpass', 1200, v * 0.7, 0.18); tone(o, t, 'triangle', 190, 160, v * 0.5, 0.1); },
    SR: (o, t, v) => tone(o, t, 'square', 820, 820, v * 0.25, 0.04),
    HH: (o, t, v) => hiss(o, t, 'highpass', 7500, v * 0.45, 0.05),
    HO: (o, t, v) => hiss(o, t, 'highpass', 6500, v * 0.45, 0.4),
    HP: (o, t, v) => hiss(o, t, 'highpass', 6000, v * 0.3, 0.03),
    T1: (o, t, v) => tone(o, t, 'sine', 240, 170, v, 0.3),
    T2: (o, t, v) => tone(o, t, 'sine', 190, 135, v, 0.32),
    F1: (o, t, v) => tone(o, t, 'sine', 130, 95, v, 0.4),
    F2: (o, t, v) => tone(o, t, 'sine', 105, 75, v, 0.45),
    C1: (o, t, v) => hiss(o, t, 'highpass', 4500, v * 0.5, 1.3),
    C2: (o, t, v) => hiss(o, t, 'highpass', 3800, v * 0.5, 1.3),
    CH: (o, t, v) => hiss(o, t, 'bandpass', 3000, v * 0.6, 1.0),
    SP: (o, t, v) => hiss(o, t, 'highpass', 7000, v * 0.5, 0.5),
    RD: (o, t, v) => { hiss(o, t, 'highpass', 8500, v * 0.3, 0.45); tone(o, t, 'sine', 3100, 3100, v * 0.08, 0.4); },
    RB: (o, t, v) => { tone(o, t, 'sine', 2500, 2500, v * 0.25, 0.6); tone(o, t, 'sine', 3700, 3700, v * 0.12, 0.5); },
  };
  // ── Samples: einmal dekodieren; fehlt eins, spielt der Synth (KLANG) ──
  function ladeProben() {
    if (probenLaden) return probenLaden;
    const el = document.getElementById('klaenge');
    if (!el) return (probenLaden = Promise.resolve());
    const jobs = [];
    for (const [st, liste] of Object.entries(JSON.parse(el.textContent))) {
      PROBEN[st] = [null, null, null];
      liste.forEach((b64, i) => {
        if (!b64) return;
        const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
        jobs.push(ctx.decodeAudioData(bytes.buffer).then(b => { PROBEN[st][i] = b; }, () => {}));
      });
    }
    return (probenLaden = Promise.all(jobs));
  }
  const ERSATZ = { F2: ['F1', 0.85] }; // zweite Stand-Tom = tiefer gestimmte erste
  // Mischung (Uli, 17.12.: „Becken viel zu laut, Kick hört man fast nicht“): Kick vorn, Becken zurück.
  // Laptop-Lautsprecher verlieren den Kick-Bass (~7 dB), daher der kräftige Zuschlag.
  const MISCHUNG = { BD: 2.2, SN: 1.0, SR: 1.0, T1: 1.1, T2: 1.1, F1: 1.1, F2: 1.1,
                     HH: 0.7, HO: 0.55, HP: 0.7, RD: 0.45, RB: 0.5, C1: 0.5, C2: 0.5, CH: 0.45 };
  const AUSKLANG = { RD: 1, RB: 1, C1: 1, C2: 1, CH: 1 }; // neuer Schlag dämpft den Nachhall des vorigen
  const letzter = {};
  function probe(out, t, sp, stufe, gain) {
    const [q, rate] = ERSATZ[sp] || [sp, 1];
    const l = PROBEN[q];
    const buf = l && (l[stufe] || l[1] || l[2] || l[0]);
    if (!buf) return false;
    const src = ctx.createBufferSource(), g = ctx.createGain();
    src.buffer = buf; src.playbackRate.value = rate; g.gain.value = gain * (MISCHUNG[sp] || 1);
    src.connect(g); g.connect(out); src.start(t);
    if (AUSKLANG[sp]) {
      const v = letzter[sp];
      if (v && v.ctx === out) v.g.gain.setTargetAtTime(0, t, 0.12);
      letzter[sp] = { g, ctx: out };
    }
    if (sp === 'HH' || sp === 'HP') { // Hi-Hat schließt: offener Klang bricht ab
      if (offeneHH) offeneHH.gain.setTargetAtTime(0, t, 0.015);
      offeneHH = null;
    } else if (sp === 'HO') offeneHH = g;
    return true;
  }
  function stimme(out, t, sp, stufe, gain) {
    if (probe(out, t, sp, stufe, gain)) return;
    const k = KLANG[sp];
    if (k) k(out, t, [0.3, 0.7, 1.0][stufe] * gain);
  }

  function klick(out, t, eins) { tone(out, t, 'sine', eins ? 2000 : 1500, eins ? 2000 : 1500, 0.35, 0.03); }

  function spiele(out, t, e) { // e = [tick, spur, akzent, ghost, vorschlaege]
    const stufe = e[2] ? 2 : e[3] ? 0 : 1;
    for (let g = e[4]; g > 0; g--) stimme(out, t - 0.03 * g, e[1], 0, 0.6); // Vorschläge leise
    stimme(out, t, e[1], stufe, 1.0);
  }

  function tempoVon(uebung) {
    const f = document.querySelector(`input.tempo[data-uebung="${uebung}"]`);
    const b = parseInt(f && f.value, 10);
    return b >= 20 && b <= 300 ? b : 80;
  }
  function original(uebung) {
    const f = document.querySelector(`input.original[data-uebung="${uebung}"]`);
    return !!f && f.checked;
  }
  const AUFNAHMEN = new Map(); // datei -> Promise<AudioBuffer>
  function ladeAufnahme(datei) {
    if (!AUFNAHMEN.has(datei))
      AUFNAHMEN.set(datei, fetch(datei).then(r => { if (!r.ok) throw new Error(datei + ': ' + r.status); return r.arrayBuffer(); })
        .then(b => ctx.decodeAudioData(b)));
    return AUFNAHMEN.get(datei);
  }
  function schleife(uebung) {
    const f = document.querySelector(`input.schleife[data-uebung="${uebung}"]`);
    return !f || f.checked;
  }

  function stop() {
    startNr++;
    offeneHH = null;
    if (timer) clearInterval(timer);
    timer = null;
    if (bus) bus.disconnect();
    bus = null;
    if (cur) {
      cur.knopf.classList.remove('laeuft');
      if (cur.cursor) cur.cursor.remove();
      const f = document.getElementById('f-' + cur.key), z = document.getElementById('z-' + cur.key);
      if (f) f.classList.remove('an');
      if (z) z.textContent = '';
    }
    cur = null;
  }

  // Ein Durchlauf = Liste [zeitTicks, art, ereignis]; Einzähler steht vor dem ersten.
  function durchlauf(d) {
    const l = d.ereignisse.map(e => [e[0], 'e', e]);
    for (const k of d.klick) l.push([k, 'k', k % TAKT === 0]);
    return l.sort((a, b) => a[0] - b[0]);
  }

  async function start(key, knopf) {
    stop();
    const mein = startNr;
    const d = JSON.parse(document.getElementById('d-' + key).textContent);
    const uebung = key.split(':')[0];
    const a = audio();
    await ladeProben(); // nur beim ersten Mal spürbar
    // Original-Aufnahme: festes Tempo der Aufnahme, die Samples schweigen
    const orig = d.aufnahme && original(uebung);
    let aufnahme = null;
    if (orig) {
      const feld = document.querySelector(`input.tempo[data-uebung="${uebung}"]`);
      if (feld) feld.value = d.aufnahme.bpm;
      try { aufnahme = await ladeAufnahme(d.aufnahme.datei); } catch (e) { aufnahme = null; }
    }
    if (mein !== startNr) return; // inzwischen gestoppt oder neu gestartet
    bus = a.createGain();
    bus.gain.value = 1.6;
    bus.connect(limiter);
    const out = bus;
    const liste = durchlauf(d);
    let bpm = aufnahme ? d.aufnahme.bpm : tempoVon(uebung);
    let tick = 60 / bpm / 24;
    let beginn = a.currentTime + 0.1 + 4 * 24 * tick; // nach 4 Klicks Einzähler
    if (aufnahme) { // ein Durchlauf = die geschnittene Phrase, nahtlos in Schleife
      const src = a.createBufferSource(), g = a.createGain();
      src.buffer = aufnahme; g.gain.value = 0.9;
      const dauer = d.takte * TAKT * tick;
      src.loop = schleife(uebung); src.loopStart = 0; src.loopEnd = Math.min(dauer, aufnahme.duration);
      src.connect(g); g.connect(bus); src.start(beginn, 0);
      if (!src.loop) src.stop(beginn + dauer);
    }
    for (let i = 0; i < 4; i++) klick(bus, a.currentTime + 0.1 + i * 24 * tick, i === 0);
    let i = 0;
    cur = { knopf, key, takte: d.takte, beginn, tick, vorher: null };
    knopf.classList.add('laeuft');
    starteAnzeige(cur);
    function schedule() {
      const bis = a.currentTime + 0.1;
      while (true) {
        if (i >= liste.length) {
          const ende = beginn + d.takte * TAKT * tick;
          if (!schleife(uebung)) { if (a.currentTime > ende) stop(); return; }
          cur.vorher = { beginn, tick };
          beginn = ende; i = 0;
          if (!aufnahme) { bpm = tempoVon(uebung); tick = 60 / bpm / 24; }
          cur.beginn = beginn; cur.tick = tick;
        }
        const [z, art, x] = liste[i];
        const t = beginn + z * tick;
        if (t > bis) return;
        if (art === 'k') klick(out, t, x); else if (!aufnahme) spiele(out, t, x);
        i++;
      }
    }
    schedule();
    timer = setInterval(schedule, 25);
  }

  // ── Fortschritt: Cursor über den Noten + Balken darunter + Einzähler ──
  // Notenzeilen (abcjs-l0, -l1 …, je 4 Takte): Taktstrich-x und Höhe relativ zum Notenkasten.
  function reihen(box, takte) {
    const r0 = box.getBoundingClientRect();
    const out = [];
    for (let l = 0; l * 4 < takte; l++) {
      const bars = [...box.querySelectorAll('.abcjs-bar.abcjs-l' + l)].map(el => el.getBoundingClientRect());
      const noten = [...box.querySelectorAll('.abcjs-note.abcjs-l' + l)].map(el => el.getBoundingClientRect());
      const alle = bars.concat(noten);
      if (!alle.length) return null;
      const xs = bars.map(r => r.left + r.width / 2 - r0.left).sort((a, b) => a - b);
      const s = [];
      for (const x of xs) if (!s.length || x - s[s.length - 1] > 4) s.push(x);
      const n = Math.min(4, takte - 4 * l);
      if (s.length === n) s.unshift(noten.length ? Math.min(...noten.map(r => r.left - r0.left)) - 6 : 0);
      if (s.length !== n + 1) return null;
      out.push({ s, top: Math.min(...alle.map(r => r.top)) - r0.top - 4,
                 hoehe: Math.max(...alle.map(r => r.bottom)) - Math.min(...alle.map(r => r.top)) + 8 });
    }
    return out;
  }
  function cursorPos(box, takte, p) {
    const rs = reihen(box, takte);
    if (!rs) return { x: box.clientWidth * (0.1 + 0.88 * p), top: 0, hoehe: box.clientHeight };
    const pos = p * takte, t = Math.min(takte - 1, Math.floor(pos));
    const r = rs[Math.floor(t / 4)], k = t % 4;
    return { x: r.s[k] + (r.s[k + 1] - r.s[k]) * (pos - t), top: r.top, hoehe: r.hoehe };
  }
  function starteAnzeige(c) {
    const box = document.getElementById('n-' + c.key);
    const f = document.getElementById('f-' + c.key), z = document.getElementById('z-' + c.key);
    if (f) f.classList.add('an');
    if (box) { c.cursor = document.createElement('div'); c.cursor.className = 'cursor'; box.appendChild(c.cursor); }
    function bild() {
      if (cur !== c) return;
      const jetzt = ctx.currentTime - (ctx.outputLatency || ctx.baseLatency || 0);
      let lauf = c;
      if (jetzt < c.beginn && c.vorher) lauf = c.vorher; // der neue Durchlauf ist schon geplant, klingt aber noch nicht
      const dauer = c.takte * TAKT * lauf.tick;
      let p = (jetzt - lauf.beginn) / dauer;
      if (p < 0) { // Einzähler
        if (z) z.textContent = Math.min(4, Math.ceil(-p * dauer / (24 * lauf.tick)));
        p = 0;
      } else if (z) z.textContent = '';
      p = Math.min(p, 0.9999);
      if (f) f.firstChild.style.width = (p * 100) + '%';
      if (c.cursor && box) {
        const q = cursorPos(box, c.takte, p);
        c.cursor.style.left = q.x + 'px'; c.cursor.style.top = q.top + 'px'; c.cursor.style.height = q.hoehe + 'px';
      }
      requestAnimationFrame(bild);
    }
    requestAnimationFrame(bild);
  }

  document.addEventListener('click', ev => {
    const p = ev.target.closest('[data-play]');
    if (p) { start(p.dataset.play, p); return; }
    if (ev.target.closest('[data-stop]')) { stop(); return; }
    const s = ev.target.closest('[data-setze-tempo]');
    if (s) document.querySelector(`input.tempo[data-uebung="${s.dataset.uebung}"]`).value = s.dataset.setzeTempo;
  });
  const geladen = () => Object.values(PROBEN).flat().filter(Boolean).length;
  window.LehrplanPlayer = { start, stop, geladen };
})();
