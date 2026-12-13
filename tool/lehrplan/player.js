// Player der Lehrplan-Kurationsseite: synthetische Schlagzeugklänge + Klick über WebAudio.
// Eine Wiedergabe zur Zeit; ■ und jeder neue ▶ stoppen zuerst. Tempo gilt ab dem nächsten Durchlauf.
(function () {
  'use strict';
  const TAKT = 96; // Ticks je 4/4-Takt (24 je Viertel)
  let ctx = null, noise = null, timer = null, cur = null;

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

  function env(t, vol, decay) {
    const g = ctx.createGain();
    g.gain.setValueAtTime(vol, t);
    g.gain.exponentialRampToValueAtTime(0.001, t + decay);
    g.connect(ctx.destination);
    return g;
  }
  function tone(t, type, f0, f1, vol, decay) {
    const o = ctx.createOscillator();
    o.type = type;
    o.frequency.setValueAtTime(f0, t);
    if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t + decay * 0.6);
    o.connect(env(t, vol, decay));
    o.start(t); o.stop(t + decay + 0.05);
  }
  function hiss(t, filt, freq, vol, decay) {
    const s = ctx.createBufferSource();
    s.buffer = noise;
    const f = ctx.createBiquadFilter();
    f.type = filt; f.frequency.value = freq;
    s.connect(f); f.connect(env(t, vol, decay));
    s.start(t); s.stop(t + decay + 0.05);
  }

  const KLANG = {
    BD: (t, v) => tone(t, 'sine', 150, 45, v * 1.2, 0.35),
    SN: (t, v) => { hiss(t, 'highpass', 1200, v * 0.7, 0.18); tone(t, 'triangle', 190, 160, v * 0.5, 0.1); },
    SR: (t, v) => tone(t, 'square', 820, 820, v * 0.25, 0.04),
    HH: (t, v) => hiss(t, 'highpass', 7500, v * 0.45, 0.05),
    HO: (t, v) => hiss(t, 'highpass', 6500, v * 0.45, 0.4),
    HP: (t, v) => hiss(t, 'highpass', 6000, v * 0.3, 0.03),
    T1: (t, v) => tone(t, 'sine', 240, 170, v, 0.3),
    T2: (t, v) => tone(t, 'sine', 190, 135, v, 0.32),
    F1: (t, v) => tone(t, 'sine', 130, 95, v, 0.4),
    F2: (t, v) => tone(t, 'sine', 105, 75, v, 0.45),
    C1: (t, v) => hiss(t, 'highpass', 4500, v * 0.5, 1.3),
    C2: (t, v) => hiss(t, 'highpass', 3800, v * 0.5, 1.3),
    CH: (t, v) => hiss(t, 'bandpass', 3000, v * 0.6, 1.0),
    SP: (t, v) => hiss(t, 'highpass', 7000, v * 0.5, 0.5),
    RD: (t, v) => { hiss(t, 'highpass', 8500, v * 0.3, 0.45); tone(t, 'sine', 3100, 3100, v * 0.08, 0.4); },
    RB: (t, v) => { tone(t, 'sine', 2500, 2500, v * 0.25, 0.6); tone(t, 'sine', 3700, 3700, v * 0.12, 0.5); },
  };
  function klick(t, eins) { tone(t, 'sine', eins ? 2000 : 1500, eins ? 2000 : 1500, 0.35, 0.03); }

  function spiele(t, e) { // e = [tick, spur, akzent, ghost, vorschlaege]
    const v = e[2] ? 1.0 : e[3] ? 0.3 : 0.7;
    const k = KLANG[e[1]];
    if (!k) return;
    for (let g = e[4]; g > 0; g--) k(t - 0.03 * g, 0.25);
    k(t, v);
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
    if (cur) cur.knopf.classList.remove('laeuft');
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
    const liste = durchlauf(d);
    let bpm = tempoVon(uebung);
    let tick = 60 / bpm / 24;
    let beginn = a.currentTime + 0.1 + 4 * 24 * tick; // nach 4 Klicks Einzähler
    for (let i = 0; i < 4; i++) klick(a.currentTime + 0.1 + i * 24 * tick, i === 0);
    let i = 0;
    cur = { knopf };
    knopf.classList.add('laeuft');
    function schedule() {
      const bis = a.currentTime + 0.1;
      while (true) {
        if (i >= liste.length) {
          const ende = beginn + d.takte * TAKT * tick;
          if (!schleife(uebung)) { if (a.currentTime > ende) stop(); return; }
          beginn = ende; i = 0;
          bpm = tempoVon(uebung); tick = 60 / bpm / 24;
        }
        const [z, art, x] = liste[i];
        const t = beginn + z * tick;
        if (t > bis) return;
        if (art === 'k') klick(t, x); else spiele(t, x);
        i++;
      }
    }
    schedule();
    timer = setInterval(schedule, 25);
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
