
  let view3d = null;

  /* ==================================================================
   * M2 · AUDIO FX — procedural Web Audio SFX
   * M6.5 — OpenAssets (CC0 1.0) SFX 10종 사전 디코드 AudioBuffer 재생으로 교체
   *   · 첫 탭/터치에서 AudioContext unlock + 1회 fetch/decode
   *   · visibilitychange hidden → suspend(일시정지) · visible → resume
   *   · 동시 재생음 상한 5개 · 무음(ha_m2_mute)/볼륨(ha_m2_sfxvol) localStorage 저장
   *   · 버퍼가 아직 없거나 실패하면 기존 오실레이터 톤으로 폴백(무음 구간 0)
   * ================================================================== */
  const AudioFX = (function () {
    let actx = null;
    const MUTE_KEY = 'ha_m2_mute';
    const VOL_KEY = 'ha_m2_sfxvol';
    const MASTER_VOL = 0.6;
    let muted = false;
    let volume = MASTER_VOL;
    try { muted = localStorage.getItem(MUTE_KEY) === '1'; } catch (e) {}
    try { const v = parseFloat(localStorage.getItem(VOL_KEY)); if (isFinite(v)) volume = Math.max(0, Math.min(1, v)); } catch (e) {}
    let lastPlay = {};
    let unlocked = false;
    let loading = false;
    const buffers = {};
    const failed = {};
    let master = null;
    let active = [];
    const MAX_POLY = 5;
    const stats = { unlocks: 0, loads: 0, plays: 0, bufPlays: 0, tonePlays: 0, fallbacks: 0, dropped: 0, throttled: 0, suspends: 0, resumes: 0, errors: 0, last: null };

    /* 파일 키 → 경로 (build_m3.py 가 mini-apps/hotel-tycoon/ 로 복사) */
    const SFX_FILES = {
      tap: 'sfx-uifx-click-soft-pluck.mp3',
      place: 'sfx-toon-bubble-pop-cute.mp3',
      coin: 'sfx-caf-register-drawer-ding.mp3',
      buildDone: 'sfx-sting-level-up-marimba.mp3',
      fanfare: 'sfx-sting-level-up-marimba.mp3',
      questDone: 'sfx-sting-quest-complete-harp.mp3',
      staffJoin: 'sfx-sting-quest-complete-harp.mp3',
      ding: 'h7-caf-counter-bell-tap.mp3',
      fever: 'sfx-toon-powerup-spark-rise.mp3',
      emoteHeart: 'sfx-pick-health-heart-blip.mp3',
      emoteAngry: 'sfx-uifx-error-soft-bonk.mp3',
      err: 'sfx-uifx-error-soft-bonk.mp3',
      emoteBomb: 'sfx-toon-balloon-pop-snap.mp3'
    };
    const SFX_GAIN = { tap: 0.35, place: 0.45, coin: 0.45, buildDone: 0.5, fanfare: 0.5, questDone: 0.5, staffJoin: 0.5, ding: 0.45, fever: 0.48, emoteHeart: 0.42, emoteAngry: 0.4, err: 0.4, emoteBomb: 0.42 };
    const SFX_HOLD = { buildDone: 900, fanfare: 900, questDone: 1500, staffJoin: 1500, fever: 900, emoteHeart: 300, emoteAngry: 300, emoteBomb: 300 };

    function ensure() {
      if (actx) return actx;
      const AC = (typeof window !== 'undefined') && (window.AudioContext || window.webkitAudioContext);
      if (!AC) return null;
      try {
        actx = new AC();
        master = actx.createGain();
        master.gain.value = volume;
        master.connect(actx.destination);
      } catch (e) { actx = null; master = null; }
      return actx;
    }
    function loadAll() {
      if (loading || typeof fetch !== 'function') return;
      const c = ensure(); if (!c) return;
      loading = true;
      const keys = Object.keys(SFX_FILES);
      const seen = {};
      for (let i = 0; i < keys.length; i++) {
        const f = SFX_FILES[keys[i]];
        if (seen[f]) continue;
        seen[f] = 1;
        (function (fname) {
          try {
            fetch(fname).then(function (r) { if (!r || !r.ok) throw new Error('http ' + (r ? r.status : 0)); return r.arrayBuffer(); })
              .then(function (ab) { return c.decodeAudioData(ab); })
              .then(function (buf) { buffers[fname] = buf; stats.loads++; })
              .catch(function () { failed[fname] = 1; stats.fallbacks++; });
          } catch (e) { failed[fname] = 1; stats.fallbacks++; }
        })(f);
      }
    }
    function unlock() {
      const c = ensure(); if (!c) return false;
      unlocked = true;
      try { if (c.state === 'suspended' && c.resume) c.resume(); } catch (e) {}
      if (!loading) { stats.unlocks++; loadAll(); }
      return true;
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
        o.connect(g); g.connect(master || c.destination);
        o.start(t0); o.stop(t0 + dur + 0.04);
        stats.tonePlays++;
      } catch (e) {}
    }
    const TONES = {
      tap: function () { tone(660, 0.055, 'sine', 0.06); tone(880, 0.045, 'sine', 0.04, 0.028); },
      coin: function () { tone(988, 0.07, 'triangle', 0.085); tone(1319, 0.13, 'triangle', 0.075, 0.065); },
      place: function () { tone(300, 0.11, 'triangle', 0.085, 0, 170); },
      buildDone: function () { tone(523, 0.09, 'triangle', 0.08); tone(659, 0.09, 'triangle', 0.08, 0.085); tone(784, 0.16, 'triangle', 0.09, 0.17); },
      ding: function () { tone(1175, 0.28, 'sine', 0.08); tone(1568, 0.36, 'sine', 0.045, 0.04); },
      fanfare: function () { const f = [523, 659, 784, 1047]; for (let i = 0; i < f.length; i++) tone(f[i], 0.22, 'triangle', 0.09, i * 0.115); },
      questDone: function () { const f = [523, 659, 784, 1047]; for (let i = 0; i < f.length; i++) tone(f[i], 0.22, 'triangle', 0.09, i * 0.115); },
      staffJoin: function () { const f = [523, 659, 784, 1047]; for (let i = 0; i < f.length; i++) tone(f[i], 0.22, 'triangle', 0.09, i * 0.115); },
      fever: function () { const f = [523, 659, 784, 1047]; for (let i = 0; i < f.length; i++) tone(f[i], 0.22, 'triangle', 0.09, i * 0.115); },
      emoteHeart: function () { tone(988, 0.08, 'sine', 0.05); tone(1319, 0.08, 'sine', 0.04, 0.05); },
      emoteAngry: function () { tone(180, 0.15, 'sawtooth', 0.045, 0, 120); },
      err: function () { tone(180, 0.15, 'sawtooth', 0.045, 0, 120); },
      emoteBomb: function () { tone(220, 0.08, 'square', 0.05); }
    };
    function pruneActive() {
      const now = (typeof performance !== 'undefined') ? performance.now() : Date.now();
      active = active.filter(function (a) { return a.until && a.until > now; });
    }
    function playBuffer(name, fname) {
      const c = ensure(); if (!c) return false;
      const buf = buffers[fname]; if (!buf) return false;
      try {
        if (c.state === 'suspended' && c.resume) c.resume();
        pruneActive();
        if (active.length >= MAX_POLY) { stats.dropped++; return true; }
        const src = c.createBufferSource();
        src.buffer = buf;
        const g = c.createGain();
        g.gain.value = (SFX_GAIN[name] !== undefined ? SFX_GAIN[name] : 0.45);
        src.connect(g); g.connect(master || c.destination);
        const dur = Math.max(0.05, buf.duration || 0.3);
        src.start(0);
        const now = (typeof performance !== 'undefined') ? performance.now() : Date.now();
        active.push({ name: name, until: now + dur * 1000 });
        stats.bufPlays++;
        return true;
      } catch (e) { stats.errors++; return false; }
    }
    function onVis() {
      try {
        if (typeof document === 'undefined' || !actx) return;
        if (document.visibilityState === 'hidden') {
          if (actx.state === 'running' && actx.suspend) { actx.suspend(); stats.suspends++; }
        } else {
          if (unlocked && actx.state === 'suspended' && actx.resume) { actx.resume(); stats.resumes++; }
        }
      } catch (e) {}
    }
    try { if (typeof document !== 'undefined' && document.addEventListener) document.addEventListener('visibilitychange', onVis); } catch (e) {}

    return {
      unlock: unlock,
      play: function (name) {
        try {
          if (muted) return;
          const now = (typeof performance !== 'undefined') ? performance.now() : Date.now();
          const hold = SFX_HOLD[name] || 70;
          if (lastPlay[name] && now - lastPlay[name] < hold) { stats.throttled++; return; }
          lastPlay[name] = now;
          stats.plays++;
          stats.last = { name: name, at: Math.round(now), buf: !!buffers[SFX_FILES[name]] };
          if (SFX_FILES[name] && buffers[SFX_FILES[name]] && unlocked) {
            if (playBuffer(name, SFX_FILES[name])) return;
          }
          if (TONES[name]) TONES[name]();
        } catch (e) {}
      },
      isMuted: function () { return muted; },
      toggle: function () {
        muted = !muted;
        try { localStorage.setItem(MUTE_KEY, muted ? '1' : '0'); } catch (e) {}
        if (!muted) { unlock(); if (TONES.tap) TONES.tap(); }
        return muted;
      },
      getVolume: function () { return volume; },
      setVolume: function (v) {
        volume = Math.max(0, Math.min(1, Number(v) || 0));
        try { localStorage.setItem(VOL_KEY, String(volume)); } catch (e) {}
        try { if (master) master.gain.value = volume; } catch (e) {}
        return volume;
      },
      isUnlocked: function () { return unlocked; },
      state: function () {
        pruneActive();
        return { unlocked: unlocked, muted: muted, volume: Math.round(volume * 100) / 100, loaded: Object.keys(buffers).length, expected: Object.keys(SFX_FILES).length,
          files: Object.keys(SFX_FILES).map(function (k) { return { name: k, file: SFX_FILES[k], loaded: !!buffers[SFX_FILES[k]], failed: !!failed[SFX_FILES[k]] }; }),
          playing: active.length, maxPoly: MAX_POLY, stats: JSON.parse(JSON.stringify(stats)) };
      },
      _files: SFX_FILES
    };
  })();
