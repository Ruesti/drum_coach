// Player der Lehrplan-Seiten: Schlagzeug-Samples (Synth als Ersatz) oder Original-Aufnahme, Klick, Mischpult.
// Eine Wiedergabe zur Zeit; ■ und jeder neue ▶ stoppen zuerst.
// Alles live während des Spielens (Uli, 17.12.): Tempo stufenlos ohne Tonänderung, Original ↔ Samples,
// Klick an/aus, Lautstärke und Stumm je Instrument.
//
// Uhr: eine Position in Ticks (24 je Viertel, negativ = Einzähler). Mit Samples läuft sie an der
// AudioContext-Uhr (Anker + Tempo); mit Original-Aufnahme folgt sie dem Audio-Element (playbackRate,
// tonhöhentreu), Klick und Cursor werden daran ausgerichtet.
(function () {
  'use strict';
  const TAKT = 96; // Ticks je 4/4-Takt (24 je Viertel)
  const VORLAUF = 0.12; // s, so weit im Voraus wird eingeplant
  const MIN_RATE = 0.5; // Original: langsamste Wiedergabe (tonhöhentreu)
  let ctx = null, noise = null, timer = null, cur = null, bus = null, limiter = null, startNr = 0;
  const PROBEN = {}; // set -> stimme -> [leise, mittel, laut] AudioBuffer (aus <script id="klaenge">)
  const SETS = { muldjord: 'Tama Superstar', drs: 'DRS (Paiste-Becken)' };
  // Pegelausgleich je Set (DRS: Kick, Stand-Tom und Crash leiser aufgenommen, gemessen 18.12.)
  const SET_PEGEL = { drs: { BD: 1.7, F1: 1.9, F2: 1.9, C1: 2.4, C2: 2.4, HO: 1.4, SN: 1.2, SR: 1.3 } };
  let probenLaden = null, offeneHH = null;

  // ── Einstellungen (bleiben im Browser gespeichert) ──
  const GRUPPEN = { kick: 'Kick', snare: 'Snare', hihat: 'Hi-Hat', toms: 'Toms', becken: 'Becken',
                    original: 'Original', klick: 'Klick' };
  const GRUPPE = { BD: 'kick', SN: 'snare', SR: 'snare', HH: 'hihat', HO: 'hihat', HP: 'hihat',
                   T1: 'toms', T2: 'toms', F1: 'toms', F2: 'toms', C1: 'becken', C2: 'becken', CH: 'becken',
                   SP: 'becken', RD: 'becken', RB: 'becken' };
  const einst = { klick: !document.body.hasAttribute('data-klick-aus'), original: true, set: 'muldjord',
                  laut: Object.fromEntries(Object.keys(GRUPPEN).map(g => [g, 1])), stumm: {} };
  try { Object.assign(einst, JSON.parse(localStorage.getItem('lehrplan-player') || '{}')); } catch (e) { /* ohne Speicher */ }
  function merke() { try { localStorage.setItem('lehrplan-player', JSON.stringify(einst)); } catch (e) { /* egal */ } }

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

  // ── Synth-Ersatz (nur für Stimmen ohne Sample) ──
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
    for (const [set, stimmen] of Object.entries(JSON.parse(el.textContent))) {
      PROBEN[set] = {};
      for (const [st, liste] of Object.entries(stimmen)) {
        PROBEN[set][st] = [null, null, null];
        liste.forEach((b64, i) => {
          if (!b64) return;
          const bytes = Uint8Array.from(atob(b64), c => c.charCodeAt(0));
          jobs.push(ctx.decodeAudioData(bytes.buffer).then(b => { PROBEN[set][st][i] = b; }, () => {}));
        });
      }
    }
    return (probenLaden = Promise.all(jobs));
  }
  const ERSATZ = { F2: ['F1', 0.85] }; // zweite Stand-Tom = tiefer gestimmte erste
  // Grundmischung (Uli, 17.12.: „Becken viel zu laut, Kick hört man fast nicht“); das Mischpult regelt darüber.
  const MISCHUNG = { BD: 2.2, SN: 1.0, SR: 1.0, T1: 1.1, T2: 1.1, F1: 1.1, F2: 1.1,
                     HH: 0.7, HO: 0.55, HP: 0.7, RD: 0.45, RB: 0.5, C1: 0.5, C2: 0.5, CH: 0.45 };
  const AUSKLANG = { RD: 1, RB: 1, C1: 1, C2: 1, CH: 1 }; // neuer Schlag dämpft den Nachhall des vorigen
  const letzter = {};
  function ziel(sp) { return (cur && cur.gruppen[GRUPPE[sp] || 'snare']) || bus; }
  function probe(t, sp, stufe, gain) {
    const [q, rate] = ERSATZ[sp] || [sp, 1];
    const set = PROBEN[einst.set] ? einst.set : 'muldjord';
    const l = (PROBEN[set] || {})[q] || (PROBEN.muldjord || {})[q]; // fehlt die Stimme im Set: aus dem ersten
    const buf = l && (l[stufe] || l[1] || l[2] || l[0]);
    if (!buf) return false;
    const src = ctx.createBufferSource(), g = ctx.createGain();
    const ausgleich = ((SET_PEGEL[set] || {})[q]) || 1;
    src.buffer = buf; src.playbackRate.value = rate; g.gain.value = gain * (MISCHUNG[sp] || 1) * ausgleich;
    src.connect(g); g.connect(ziel(sp)); src.start(t);
    if (AUSKLANG[sp]) {
      const v = letzter[sp];
      if (v && v.bus === bus) v.g.gain.setTargetAtTime(0, t, 0.12);
      letzter[sp] = { g, bus };
    }
    if (sp === 'HH' || sp === 'HP') { // Hi-Hat schließt: offener Klang bricht ab
      if (offeneHH) offeneHH.gain.setTargetAtTime(0, t, 0.015);
      offeneHH = null;
    } else if (sp === 'HO') offeneHH = g;
    return true;
  }
  function stimme(t, sp, stufe, gain) {
    if (probe(t, sp, stufe, gain)) return;
    const k = KLANG[sp];
    if (k) k(ziel(sp), t, [0.3, 0.7, 1.0][stufe] * gain);
  }
  function klick(t, eins) {
    tone(cur ? cur.gruppen.klick : bus, t, 'sine', eins ? 2000 : 1500, eins ? 2000 : 1500, 0.35, 0.03);
  }
  function spiele(t, e) { // e = [tick, spur, akzent, ghost, vorschlaege]
    const stufe = e[2] ? 2 : e[3] ? 0 : 1;
    for (let g = e[4]; g > 0; g--) stimme(t - 0.03 * g, e[1], 0, 0.6); // Vorschläge leise
    stimme(t, e[1], stufe, 1.0);
  }

  // ── Übungs-Felder ──
  const feld = (art, uebung) => document.querySelector(`input.${art}[data-uebung="${uebung}"]`);
  function tempoVon(uebung) {
    const b = parseFloat(feld('tempo', uebung) && feld('tempo', uebung).value);
    return b >= 20 && b <= 300 ? b : 80;
  }
  function schleife(uebung) { const f = feld('schleife', uebung); return !f || f.checked; }

  // ── Uhr ──
  const tps = c => c.bpm * 24 / 60; // Ticks je Sekunde
  function posBei(c, t) { return c.anker.pos + (t - c.anker.t) * tps(c); }
  function zeitBei(c, pos) { return c.anker.t + (pos - c.anker.pos) / tps(c); }
  function neuAnkern(c) { const t = ctx.currentTime; c.anker = { t, pos: posBei(c, t) }; }

  // Original-Aufnahme als Audio-Element (playbackRate ändert das Tempo ohne Tonhöhe)
  function aufnahmeElement(c) {
    if (c.el || !c.d.aufnahme) return c.el;
    const el = new Audio();
    el.src = c.d.aufnahme.datei; el.preload = 'auto'; el.loop = schleife(c.uebung);
    el.preservesPitch = true; el.mozPreservesPitch = true; el.webkitPreservesPitch = true;
    const quelle = ctx.createMediaElementSource(el);
    quelle.connect(c.gruppen.original);
    c.el = el; c.elLetzte = 0; c.elRunde = 0;
    return el;
  }
  function elPos(c) { // Position der Aufnahme in Ticks seit Zeilenbeginn, Runden mitgezählt
    const p = c.el.currentTime * c.d.aufnahme.bpm * 24 / 60;
    if (p < c.elLetzte - c.total / 2) c.elRunde++;
    c.elLetzte = p;
    return c.elRunde * c.total + p;
  }
  function originalAn(c) { return !!(c.d.aufnahme && einst.original); }

  function stop() {
    startNr++;
    offeneHH = null;
    if (timer) clearInterval(timer);
    timer = null;
    if (cur && cur.el) { cur.el.pause(); cur.el.removeAttribute('src'); }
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
    leiste();
  }

  function liste(d) { // [tick, art, x] eines Durchlaufs, sortiert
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
    if (mein !== startNr) return; // inzwischen gestoppt oder neu gestartet
    bus = a.createGain();
    bus.gain.value = 1.6;
    bus.connect(limiter);
    const gruppen = {};
    for (const g of Object.keys(GRUPPEN)) {
      gruppen[g] = a.createGain();
      gruppen[g].gain.value = einst.stumm[g] ? 0 : einst.laut[g];
      gruppen[g].connect(bus);
    }
    const c = cur = { key, knopf, d, uebung, gruppen, total: d.takte * TAKT, liste: liste(d),
                      bpm: tempoVon(uebung), runde: -1, i: 0, el: null };
    if (originalAn(c)) { aufnahmeElement(c); c.bpm = Math.max(c.bpm, MIN_RATE * c.d.aufnahme.bpm); }
    c.anker = { t: a.currentTime + 0.1, pos: -4 * 24 }; // 4 Klicks Einzähler
    knopf.classList.add('laeuft');
    starteAnzeige(c);
    leiste();
    plane();
    timer = setInterval(plane, 25);
  }

  // Original synchron halten: läuft das Element, ist es die Uhr; vor dem Start (Einzähler) die AudioContext-Uhr.
  function folgeAufnahme(c) {
    const el = c.el;
    if (!el || !originalAn(c)) return;
    el.playbackRate = c.bpm / c.d.aufnahme.bpm;
    const jetzt = ctx.currentTime;
    const pos = posBei(c, jetzt);
    if (el.paused) {
      if (pos >= -tps(c) * 0.05) { // gleich geht's los: an der passenden Stelle einsetzen
        el.currentTime = Math.max(0, pos % c.total) / (c.d.aufnahme.bpm * 24 / 60);
        c.elLetzte = 0; c.elRunde = Math.floor(Math.max(0, pos) / c.total);
        el.play().catch(() => {});
      }
      return;
    }
    if (el.currentTime > 0) c.anker = { t: jetzt, pos: elPos(c) };
  }

  function plane() {
    const c = cur;
    if (!c) return;
    folgeAufnahme(c);
    const jetzt = ctx.currentTime;
    const bis = posBei(c, jetzt + VORLAUF);
    const orig = originalAn(c) && c.el;
    for (;;) {
      let pos, art, x;
      if (c.runde < 0) { // Einzähler: 4 Klicks (immer, auch ohne Klick)
        if (c.i >= 4) { c.runde = 0; c.i = 0; continue; }
        pos = -96 + c.i * 24; art = 'k'; x = c.i === 0;
      } else {
        if (c.i >= c.liste.length) {
          if (!schleife(c.uebung)) { if (posBei(c, jetzt) > c.total) stop(); return; }
          c.runde++; c.i = 0;
        }
        const it = c.liste[c.i];
        pos = c.runde * c.total + it[0]; art = it[1]; x = it[2];
      }
      if (pos > bis) return;
      const t = zeitBei(c, pos);
      c.i++;
      if (t < jetzt - 0.01) continue; // verpasst (z. B. nach Tempowechsel) — nicht nachholen
      if (art === 'k') { if (c.runde < 0 || einst.klick) klick(t, x); }
      else if (!orig) spiele(t, x);
    }
  }

  // ── live ändern ──
  function setzeTempo(bpm) {
    const c = cur;
    if (!c || !(bpm >= 20 && bpm <= 300)) return;
    if (originalAn(c)) bpm = Math.max(bpm, MIN_RATE * c.d.aufnahme.bpm); // darunter hält der Browser die Tonhöhe nicht
    neuAnkern(c);
    c.bpm = bpm;
    if (c.el) c.el.playbackRate = bpm / c.d.aufnahme.bpm;
    const f = feld('tempo', c.uebung);
    if (f && document.activeElement !== f) f.value = Math.round(bpm);
    leiste();
  }
  function setzeOriginal(an) {
    einst.original = an; merke();
    const c = cur;
    if (!c || !c.d.aufnahme) { leiste(); return; }
    neuAnkern(c);
    if (an) { aufnahmeElement(c); if (c.bpm < MIN_RATE * c.d.aufnahme.bpm) c.bpm = MIN_RATE * c.d.aufnahme.bpm; }
    else if (c.el) c.el.pause();
    leiste();
  }
  function setzeKlick(an) { einst.klick = an; merke(); leiste(); }
  function setzeSet(set) { if (SETS[set]) { einst.set = set; merke(); } leiste(); } // wirkt ab dem nächsten Schlag
  function setzeLaut(g, v, stumm) {
    if (v !== undefined) einst.laut[g] = v;
    if (stumm !== undefined) einst.stumm[g] = stumm;
    merke();
    if (cur) cur.gruppen[g].gain.setTargetAtTime(einst.stumm[g] ? 0 : einst.laut[g], ctx.currentTime, 0.02);
    leiste();
  }

  // ── Bedienleiste (unten, solange etwas spielt) ──
  let leisteEl = null, pultOffen = false;
  function baueLeiste() {
    leisteEl = document.createElement('div');
    leisteEl.className = 'leiste';
    leisteEl.innerHTML = `
      <button data-stop title="Stopp">■</button>
      <span class="l-name"></span>
      <label class="l-tempo">Tempo <input type="range" min="30" max="240" step="1" class="l-regler">
        <input type="number" min="20" max="300" class="l-zahl"> BPM <span class="l-orig leise"></span></label>
      <label><input type="checkbox" class="l-klick"> Klick</label>
      <span class="l-quelle"><label><input type="radio" name="l-quelle" value="orig"> Original</label>
        <label><input type="radio" name="l-quelle" value="samples"> Samples</label></span>
      <label class="l-setwahl">Set <select class="l-set">${Object.entries(SETS).map(([k, n]) =>
        `<option value="${k}">${n}</option>`).join('')}</select></label>
      <button class="l-pultknopf" title="Lautstärke je Instrument">Mischpult ▾</button>
      <div class="l-pult" hidden></div>`;
    document.body.appendChild(leisteEl);
    const pult = leisteEl.querySelector('.l-pult');
    pult.innerHTML = Object.entries(GRUPPEN).map(([g, n]) => `<label class="l-kanal">${n}
      <input type="range" min="0" max="1.5" step="0.05" data-laut="${g}">
      <button data-stumm="${g}" title="stumm">M</button></label>`).join('');
    const regler = leisteEl.querySelector('.l-regler'), zahl = leisteEl.querySelector('.l-zahl');
    regler.addEventListener('input', () => setzeTempo(+regler.value));
    zahl.addEventListener('change', () => setzeTempo(+zahl.value));
    leisteEl.querySelector('.l-klick').addEventListener('change', ev => setzeKlick(ev.target.checked));
    leisteEl.querySelector('.l-set').addEventListener('change', ev => setzeSet(ev.target.value));
    for (const r of leisteEl.querySelectorAll('input[name="l-quelle"]'))
      r.addEventListener('change', () => setzeOriginal(r.value === 'orig' && r.checked));
    leisteEl.querySelector('.l-pultknopf').addEventListener('click', () => { pultOffen = !pultOffen; leiste(); });
    pult.addEventListener('input', ev => { const g = ev.target.dataset.laut; if (g) setzeLaut(g, +ev.target.value); });
    pult.addEventListener('click', ev => { const g = ev.target.dataset.stumm; if (g) setzeLaut(g, undefined, !einst.stumm[g]); });
  }
  function leiste() {
    if (!leisteEl) baueLeiste();
    const c = cur;
    leisteEl.classList.toggle('an', !!c);
    if (!c) return;
    const titel = document.querySelector(`[id="${c.uebung}"] h3`);
    leisteEl.querySelector('.l-name').textContent =
      (titel ? titel.textContent : c.uebung) + ' · Zeile ' + c.key.split(':')[1];
    const regler = leisteEl.querySelector('.l-regler'), zahl = leisteEl.querySelector('.l-zahl');
    if (document.activeElement !== regler) regler.value = Math.round(c.bpm);
    if (document.activeElement !== zahl) zahl.value = Math.round(c.bpm);
    leisteEl.querySelector('.l-orig').textContent = c.d.aufnahme ? `(Aufnahme: ${c.d.aufnahme.bpm})` : '';
    leisteEl.querySelector('.l-klick').checked = einst.klick;
    leisteEl.querySelector('.l-set').value = einst.set;
    leisteEl.querySelector('.l-setwahl').classList.toggle('aus', originalAn(c));
    const q = leisteEl.querySelector('.l-quelle');
    q.hidden = !c.d.aufnahme;
    for (const r of q.querySelectorAll('input')) r.checked = (r.value === 'orig') === einst.original;
    const pult = leisteEl.querySelector('.l-pult');
    pult.hidden = !pultOffen;
    const nurOriginal = originalAn(c);
    for (const k of pult.querySelectorAll('.l-kanal')) {
      const g = k.querySelector('[data-laut]').dataset.laut;
      const aus = nurOriginal ? !['original', 'klick'].includes(g) : g === 'original';
      k.classList.toggle('aus', aus);
      k.title = aus ? (nurOriginal ? 'Die Original-Aufnahme ist fertig gemischt — hier wirken nur „Original“ und „Klick“.'
                                    : 'Nur im Original-Modus') : '';
    }
    for (const r of pult.querySelectorAll('[data-laut]')) if (document.activeElement !== r) r.value = einst.laut[r.dataset.laut];
    for (const b of pult.querySelectorAll('[data-stumm]')) b.classList.toggle('stumm', !!einst.stumm[b.dataset.stumm]);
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
      const pos = posBei(c, ctx.currentTime - (ctx.outputLatency || ctx.baseLatency || 0));
      let p;
      if (pos < 0) { // Einzähler
        if (z) z.textContent = Math.min(4, Math.ceil(-pos / 24));
        p = 0;
      } else {
        if (z) z.textContent = '';
        p = (pos % c.total) / c.total;
      }
      p = Math.min(p, 0.9999);
      if (f) f.firstChild.style.width = (p * 100) + '%';
      if (c.cursor && box) {
        const q = cursorPos(box, c.d.takte, p);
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
    if (s) {
      feld('tempo', s.dataset.uebung).value = s.dataset.setzeTempo;
      if (cur && cur.uebung === s.dataset.uebung) setzeTempo(+s.dataset.setzeTempo);
    }
  });
  document.addEventListener('input', ev => { // Tempo-Feld der laufenden Übung wirkt sofort
    const f = ev.target;
    if (cur && f.matches && f.matches('input.tempo') && f.dataset.uebung === cur.uebung) setzeTempo(+f.value);
  });
  const geladen = () => Object.values(PROBEN).flatMap(s => Object.values(s)).flat().filter(Boolean).length;
  const zustand = () => cur && { pos: posBei(cur, ctx.currentTime), bpm: cur.bpm, original: originalAn(cur) && !!cur.el,
                                 elZeit: cur.el ? cur.el.currentTime : null, elRate: cur.el ? cur.el.playbackRate : null };
  window.LehrplanPlayer = { start, stop, geladen, setzeTempo, setzeOriginal, setzeKlick, setzeLaut, setzeSet, zustand };
})();
