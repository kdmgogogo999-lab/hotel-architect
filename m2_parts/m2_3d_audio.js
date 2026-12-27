
  let view3d = null;

  /* ==================================================================
   * M2 · AUDIO FX — procedural Web Audio SFX (muteable, no assets)
   * ================================================================== */
  const AudioFX = (function () {
    let actx = null;
    const MUTE_KEY = 'ha_m2_mute';
    let muted = false;
    try { muted = localStorage.getItem(MUTE_KEY) === '1'; } catch (e) {}
    let lastPlay = {};
    function ensure() {
      if (actx) return actx;
      const AC = (typeof window !== 'undefined') && (window.AudioContext || window.webkitAudioContext);
      if (!AC) return null;
      try { actx = new AC(); } catch (e) { actx = null; }
      return actx;
    }
    function tone(freq, dur, type, vol, delay, slide) {
      if (muted) return;
      const c = ensure(); if (!c) return;
      try {
        if (c.state === 'suspended' && c.resume) c.resume();
        const t0 = c.currentTime + (delay || 0);
        const o = c.createOscillator(), g = c.createGain();
        o.type = type || 'sine';
        o.frequency.setValueAtTime(freq, t0);
        if (slide) { try { o.frequency.exponentialRampToValueAtTime(Math.max(30, slide), t0 + dur); } catch (e) {} }
        g.gain.setValueAtTime(0.0001, t0);
        g.gain.exponentialRampToValueAtTime(Math.max(0.0002, vol || 0.09), t0 + 0.012);
        g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
        o.connect(g); g.connect(c.destination);
        o.start(t0); o.stop(t0 + dur + 0.04);
      } catch (e) {}
    }
    const SFX = {
      tap: function () { tone(660, 0.055, 'sine', 0.06); tone(880, 0.045, 'sine', 0.04, 0.028); },
      coin: function () { tone(988, 0.07, 'triangle', 0.085); tone(1319, 0.13, 'triangle', 0.075, 0.065); },
      place: function () { tone(300, 0.11, 'triangle', 0.085, 0, 170); },
      buildDone: function () { tone(523, 0.09, 'triangle', 0.08); tone(659, 0.09, 'triangle', 0.08, 0.085); tone(784, 0.16, 'triangle', 0.09, 0.17); },
      ding: function () { tone(1175, 0.28, 'sine', 0.08); tone(1568, 0.36, 'sine', 0.045, 0.04); },
      fanfare: function () { const f = [523, 659, 784, 1047]; for (let i = 0; i < f.length; i++) tone(f[i], 0.22, 'triangle', 0.09, i * 0.115); },
      err: function () { tone(180, 0.15, 'sawtooth', 0.045, 0, 120); }
    };
    return {
      unlock: function () { const c = ensure(); try { if (c && c.state === 'suspended' && c.resume) c.resume(); } catch (e) {} },
      play: function (name) {
        try {
          const now = (typeof performance !== 'undefined') ? performance.now() : Date.now();
          if (lastPlay[name] && now - lastPlay[name] < 70) return;
          lastPlay[name] = now;
          if (SFX[name]) SFX[name]();
        } catch (e) {}
      },
      isMuted: function () { return muted; },
      toggle: function () {
        muted = !muted;
        try { localStorage.setItem(MUTE_KEY, muted ? '1' : '0'); } catch (e) {}
        if (!muted) SFX.tap();
        return muted;
      }
    };
  })();
