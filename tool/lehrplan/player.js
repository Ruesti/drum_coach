// Player der Lehrplan-Kurationsseite: synthetische Schlagzeugklänge + Klick über WebAudio.
// Eine Wiedergabe zur Zeit; ■ und jeder neue ▶ stoppen zuerst. Tempo gilt ab dem nächsten Durchlauf.
(function () {
  'use strict';
  const TAKT = 96; // Ticks je 4/4-Takt (24 je Viertel)
  let ctx = null, noise = null, timer = null, cur = null, bus = null;

  function audio() {
    if (!ctx) {
      ctx = new (window.AudioContext || window.webkitAudioContext)();
      noise = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
      const d = noise.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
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
  function klick(out, t, eins) { tone(out, t, 'sine', eins ? 2000 : 1500, eins ? 2000 : 1500, 0.35, 0.03); }

  function spiele(out, t, e) { // e = [tick, spur, akzent, ghost, vorschlaege]
    const v = e[2] ? 1.0 : e[3] ? 0.3 : 0.7;
    const k = KLANG[e[1]];
    if (!k) return;
    for (let g = e[4]; g > 0; g--) k(out, t - 0.03 * g, 0.25);
    k(out, t, v);
  }

  function tempoVon(uebung) {
    const f = document.querySelector(`input.tempo[data-uebung="${uebung}"]`);
    const b = parseInt(f && f.value, 10);
    return b >= 20 && b <= 300 ? b : 80;
  }
  function schleife(uebung) {
    const f = document.querySelector(`input.schleife[data-uebung="${uebung}"]`);
    return !f || f.checked;
  }

  function stop() {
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

  function start(key, knopf) {
    stop();
    const d = JSON.parse(document.getElementById('d-' + key).textContent);
    const uebung = key.split(':')[0];
    const a = audio();
    bus = a.createGain();
    bus.connect(a.destination);
    const out = bus;
    const liste = durchlauf(d);
    let bpm = tempoVon(uebung);
    let tick = 60 / bpm / 24;
    let beginn = a.currentTime + 0.1 + 4 * 24 * tick; // nach 4 Klicks Einzähler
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
          bpm = tempoVon(uebung); tick = 60 / bpm / 24;
          cur.beginn = beginn; cur.tick = tick;
        }
        const [z, art, x] = liste[i];
        const t = beginn + z * tick;
        if (t > bis) return;
        if (art === 'k') klick(out, t, x); else spiele(out, t, x);
        i++;
      }
    }
    schedule();
    timer = setInterval(schedule, 25);
  }

  // ── Fortschritt: Cursor über den Noten + Balken darunter + Einzähler ──
  // x-Positionen der Taktstriche (abcjs-bar) relativ zum Notenkasten; Cursor läuft je Takt linear.
  function taktstriche(box) {
    const r0 = box.getBoundingClientRect();
    const xs = [...box.querySelectorAll('.abcjs-bar')].map(el => {
      const r = el.getBoundingClientRect(); return r.left + r.width / 2 - r0.left;
    }).sort((a, b) => a - b);
    const out = [];
    for (const x of xs) if (!out.length || x - out[out.length - 1] > 4) out.push(x);
    return out;
  }
  function cursorX(box, takte, p) {
    let s = taktstriche(box);
    if (s.length === takte) { // Anfangsstrich fehlt: Beginn = erste Note
      const r0 = box.getBoundingClientRect();
      const n = [...box.querySelectorAll('.abcjs-note')].map(el => el.getBoundingClientRect().left - r0.left);
      s = [n.length ? Math.min(...n) - 6 : 0, ...s];
    }
    if (s.length !== takte + 1) { const w = box.clientWidth; return w * (0.1 + 0.88 * p); }
    const pos = p * takte, t = Math.min(takte - 1, Math.floor(pos));
    return s[t] + (s[t + 1] - s[t]) * (pos - t);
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
      if (c.cursor && box) c.cursor.style.left = cursorX(box, c.takte, p) + 'px';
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
  window.LehrplanPlayer = { start, stop };
})();
