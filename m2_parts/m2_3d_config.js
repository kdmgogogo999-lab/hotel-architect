
  /* ==================================================================
   * M2 · 3D ENGINE CONFIG — modular tables
   * (team refinements: Gemini PBR/lighting, GPT perf contract, Muse species/details
   *  can be dropped into these tables without touching the engine)
   * ================================================================== */
  // M2.1: a brand-new game starts in warm morning daylight (~08:30) instead of 00:00 midnight.
  // Visual clock offset only — the M1 simulation clock (G.gameTime / day roll) is untouched.
  const H3_START_HOUR = 8.5;

  const H3_PERF = {
    maxPixelRatio: 1.5,           // GPT #295 contract: clamp for Android WebView
    mediumPixelRatio: 1.25,
    minPixelRatio: 1,
    shadowMapSize: 1024,          // phones / narrow screens (PCFSoft 1024²)
    shadowMapSizeWide: 2048,      // tablets & desktop
    shadowRadius: 3.0,
    maxPointLights: 4,
    fogNear: 20,
    fogFar: 78,
    shadowSoftness: 0.6,
    slowFrameMs: 22,              // p95 budget: drop pixel ratio when avg frame > 22ms over ~3s
    slowStreakWindows: 3,
    wallThickness: 0.42,          // M2.1 slim architectural walls (was 0.94 full-tile blocks)
    wallHeight: 0.56
  };

  // PBR material table — every surface gets diffuse + bump + roughness maps where it matters.
  // color hex · roughness · metalness · bumpScale · tex (from H3TEX) · rough (roughnessMap tex)
  const H3_MAT = {
    woodOak:     { color: 0xd8a668, roughness: 0.72, metalness: 0.00, bumpScale: 0.035, tex: 'wood' },
    woodLight:   { color: 0xecd2a6, roughness: 0.76, metalness: 0.00, bumpScale: 0.030, tex: 'wood' },
    woodWalnut:  { color: 0x8a5a3c, roughness: 0.68, metalness: 0.00, bumpScale: 0.040, tex: 'wood' },
    darkWood:    { color: 0x4b3527, roughness: 0.70, metalness: 0.00, bumpScale: 0.035, tex: 'wood' },
    cedar:       { color: 0xcf9560, roughness: 0.78, metalness: 0.00, bumpScale: 0.050, tex: 'cedar' },
    hinoki:      { color: 0xe6c28e, roughness: 0.72, metalness: 0.00, bumpScale: 0.040, tex: 'cedar' },
    rattan:      { color: 0xd9ae6e, roughness: 0.80, metalness: 0.00, bumpScale: 0.045, tex: 'fabric' },
    brass:       { color: 0xd9a94a, roughness: 0.34, metalness: 0.85, bumpScale: 0.012, tex: 'brass', rough: 'brass' },
    gold:        { color: 0xf0c25a, roughness: 0.27, metalness: 0.90, bumpScale: 0.010, tex: 'brass', rough: 'brass' },
    iron:        { color: 0x5a5f6b, roughness: 0.46, metalness: 0.65, bumpScale: 0.020, tex: 'brass' },
    steel:       { color: 0xc3c9d1, roughness: 0.34, metalness: 0.70, bumpScale: 0.015, tex: 'brass' },
    plaster:     { color: 0xf6ead8, roughness: 0.90, metalness: 0.00, bumpScale: 0.030, tex: 'plaster' },
    plasterWarm: { color: 0xf2dfc2, roughness: 0.90, metalness: 0.00, bumpScale: 0.030, tex: 'plaster' },
    fabricWhite: { color: 0xfbf6ee, roughness: 0.86, metalness: 0.00, bumpScale: 0.030, tex: 'fabric' },
    fabricCream: { color: 0xf1e3c9, roughness: 0.86, metalness: 0.00, bumpScale: 0.030, tex: 'fabric' },
    fabricGray:  { color: 0xb8bcc4, roughness: 0.88, metalness: 0.00, bumpScale: 0.030, tex: 'fabric' },
    leather:     { color: 0x8b5e4a, roughness: 0.55, metalness: 0.00, bumpScale: 0.025, tex: 'fabric' },
    leatherDark: { color: 0x5c3f33, roughness: 0.55, metalness: 0.00, bumpScale: 0.025, tex: 'fabric' },
    marble:      { color: 0xf7f4ef, roughness: 0.32, metalness: 0.00, bumpScale: 0.010, tex: 'marble', rough: 'marble' },
    ceramic:     { color: 0xfcfaf5, roughness: 0.24, metalness: 0.00, bumpScale: 0.008, tex: 'tile' },
    mirror:      { color: 0xcfe6f2, roughness: 0.06, metalness: 0.92, bumpScale: 0.000, tex: null },
    glass:       { color: 0xcfe8f2, roughness: 0.08, metalness: 0.10, bumpScale: 0.000, tex: null, transparent: true, opacity: 0.32, depthWrite: false },
    glassFabric: { color: 0xffffff, roughness: 0.90, metalness: 0.00, bumpScale: 0.020, tex: 'fabric', transparent: true, opacity: 0.50, depthWrite: false },
    water:       { color: 0x8fdfe6, roughness: 0.08, metalness: 0.10, bumpScale: 0.060, tex: 'water', transparent: true, opacity: 0.80, emissive: 0x2a7f92, emissiveIntensity: 0.25, depthWrite: false },
    waterbed:    { color: 0x74c9df, roughness: 0.16, metalness: 0.05, bumpScale: 0.050, tex: 'water', transparent: true, opacity: 0.88, emissive: 0x1f6f88, emissiveIntensity: 0.22 },
    leaf:        { color: 0x5fae62, roughness: 0.82, metalness: 0.00, bumpScale: 0.030, tex: 'fabric' },
    leafDark:    { color: 0x3f8a6d, roughness: 0.82, metalness: 0.00, bumpScale: 0.030, tex: 'fabric' },
    leafPink:    { color: 0xf3a7bd, roughness: 0.82, metalness: 0.00, bumpScale: 0.030, tex: 'fabric' },
    soil:        { color: 0x6b4c36, roughness: 0.95, metalness: 0.00, bumpScale: 0.040, tex: 'plaster' },
    terracotta:  { color: 0xd08a64, roughness: 0.85, metalness: 0.00, bumpScale: 0.030, tex: 'plaster' },
    stone:       { color: 0xbdb8ae, roughness: 0.88, metalness: 0.00, bumpScale: 0.050, tex: 'road' },
    rugRose:     { color: 0xe7a7ae, roughness: 0.92, metalness: 0.00, bumpScale: 0.050, tex: 'carpet' },
    rugBlue:     { color: 0x9fb6d6, roughness: 0.92, metalness: 0.00, bumpScale: 0.050, tex: 'carpet' },
    rugSage:     { color: 0xb2cfb2, roughness: 0.92, metalness: 0.00, bumpScale: 0.050, tex: 'carpet' },
    rugCream:    { color: 0xf0e2c8, roughness: 0.92, metalness: 0.00, bumpScale: 0.050, tex: 'carpet' },
    rugGold:     { color: 0xe8c470, roughness: 0.92, metalness: 0.00, bumpScale: 0.050, tex: 'carpet' },
    rugPlum:     { color: 0x9a6ba8, roughness: 0.92, metalness: 0.00, bumpScale: 0.050, tex: 'carpet' },
    bulbWarm:    { color: 0xfff3d0, roughness: 0.40, metalness: 0.00, emissive: 0xffc766, emissiveIntensity: 0.60, glow: true },
    bulbCool:    { color: 0xe8f8ff, roughness: 0.40, metalness: 0.00, emissive: 0x9fe2ff, emissiveIntensity: 0.50, glow: true },
    shadeWarm:   { color: 0xffe9bd, roughness: 0.80, metalness: 0.00, tex: 'fabric', emissive: 0xffb95e, emissiveIntensity: 0.35, glow: true },
    neonPink:    { color: 0xff6fb5, roughness: 0.35, metalness: 0.00, emissive: 0xff3d9a, emissiveIntensity: 1.30, glow: true },
    neonCyan:    { color: 0x7fe9ff, roughness: 0.35, metalness: 0.00, emissive: 0x2ad4ff, emissiveIntensity: 1.20, glow: true },
    neonGold:    { color: 0xffe08a, roughness: 0.35, metalness: 0.00, emissive: 0xffb32e, emissiveIntensity: 1.20, glow: true },
    flame:       { color: 0xffb347, roughness: 0.50, metalness: 0.00, emissive: 0xff7a1e, emissiveIntensity: 1.50, glow: true },
    screen:      { color: 0x9fc8ef, roughness: 0.25, metalness: 0.00, tex: 'screen', emissive: 0x5b9fe0, emissiveIntensity: 0.60, glow: true },
    windowGlow:  { color: 0xffe6b0, roughness: 0.30, metalness: 0.00, emissive: 0xffc56a, emissiveIntensity: 0.25, glow: true },
    black:       { color: 0x2c2a30, roughness: 0.60, metalness: 0.10, bumpScale: 0.020, tex: 'plaster' },
    white:       { color: 0xfdfbf7, roughness: 0.72, metalness: 0.00, bumpScale: 0.020, tex: 'plaster' },
    signMat:     { color: 0xffffff, roughness: 0.78, metalness: 0.00, bumpScale: 0.010, tex: 'sign' },
    steamMat:    { color: 0xffffff, roughness: 1.00, metalness: 0.00, transparent: true, opacity: 0.40, depthWrite: false }
  };

  // Dynamic tint helper material keys (tinted fabric / wood / paint by item color)
  // h3TintMat(def.color, 'fabric'|'wood'|'plaster'|'brass', roughness)

  // Lighting keyframes: morning → noon → golden sunset → cozy night (hour 0..24)
  const H3_LIGHT_KEYS = [
    { h: 0.0,  skyTop: 0x24315e, skyBot: 0x44578a, fog: 0x3a4a7a, hemiSky: 0xa9b8e8, hemiGnd: 0x55637a, hemi: 0.88, sunCol: 0xbccaff, sunI: 1.02, sunEl: 0.95, sunAz: -0.55, night: 1.00, exposure: 1.08 },
    { h: 4.8,  skyTop: 0x24315e, skyBot: 0x44578a, fog: 0x3a4a7a, hemiSky: 0xa9b8e8, hemiGnd: 0x55637a, hemi: 0.88, sunCol: 0xbccaff, sunI: 1.02, sunEl: 0.95, sunAz: -0.55, night: 1.00, exposure: 1.08 },
    { h: 6.0,  skyTop: 0x515b9a, skyBot: 0xf2a480, fog: 0xd99c88, hemiSky: 0xd9b9c9, hemiGnd: 0x6d6552, hemi: 0.86, sunCol: 0xffc08e, sunI: 1.35, sunEl: 0.22, sunAz: 1.15, night: 0.55, exposure: 1.02 },
    { h: 7.8,  skyTop: 0x84b6e2, skyBot: 0xfbe6c2, fog: 0xf2e2c8, hemiSky: 0xd8ecff, hemiGnd: 0x9db87d, hemi: 0.95, sunCol: 0xffe2b4, sunI: 2.05, sunEl: 0.62, sunAz: 1.05, night: 0.12, exposure: 1.02 },
    { h: 12.0, skyTop: 0x77b7ef, skyBot: 0xe8f5ea, fog: 0xdcefdc, hemiSky: 0xe4f3ff, hemiGnd: 0xa9c98a, hemi: 1.02, sunCol: 0xfff4dc, sunI: 2.45, sunEl: 1.12, sunAz: 0.35, night: 0.00, exposure: 1.04 },
    { h: 15.6, skyTop: 0x7fb4e8, skyBot: 0xf6edd6, fog: 0xece8d2, hemiSky: 0xe0efff, hemiGnd: 0xa8c48a, hemi: 0.96, sunCol: 0xffe6bc, sunI: 2.15, sunEl: 0.82, sunAz: -0.45, night: 0.04, exposure: 1.03 },
    { h: 17.6, skyTop: 0x8a7fc4, skyBot: 0xffb074, fog: 0xf2b58e, hemiSky: 0xffd9b8, hemiGnd: 0x8f8163, hemi: 0.86, sunCol: 0xffa25c, sunI: 1.85, sunEl: 0.34, sunAz: -0.95, night: 0.42, exposure: 1.02 },
    { h: 19.2, skyTop: 0x4a4c8f, skyBot: 0xef8f7a, fog: 0xb8798a, hemiSky: 0xc9a9cc, hemiGnd: 0x5c5a5c, hemi: 0.80, sunCol: 0xff8e6a, sunI: 1.05, sunEl: 0.14, sunAz: -1.15, night: 0.78, exposure: 1.03 },
    { h: 20.6, skyTop: 0x24315e, skyBot: 0x44578a, fog: 0x3a4a7a, hemiSky: 0xa9b8e8, hemiGnd: 0x55637a, hemi: 0.88, sunCol: 0xbccaff, sunI: 1.02, sunEl: 0.95, sunAz: -0.55, night: 1.00, exposure: 1.08 },
    { h: 24.0, skyTop: 0x24315e, skyBot: 0x44578a, fog: 0x3a4a7a, hemiSky: 0xa9b8e8, hemiGnd: 0x55637a, hemi: 0.88, sunCol: 0xbccaff, sunI: 1.02, sunEl: 0.95, sunAz: -0.55, night: 1.00, exposure: 1.08 }
  ];

  // 12 animal species — signature 3D silhouettes + Muse #294 signature props:
  // prop: 'honey' | 'bell' | 'scarf' | 'acorn' | 'glasses' | 'umbrella' | 'crown' | 'earth' | 'bamboo' | 'carrot' | 'muffler' | 'knit'
  const H3_SPECIES3D = {
    rabbit:   { ears: 'long',    earInner: '#ffc4d4', belly: '#ffffff', tail: 'puff',  snout: 'none',    extras: ['buck', 'foldEar'], prop: 'carrot' },
    bear:     { ears: 'round',   earInner: '#e8c2a0', belly: '#f3d9bd', tail: 'puff',  snout: 'muzzle',  extras: [], prop: 'honey' },
    cat:      { ears: 'pointy',  earInner: '#ffd0a1', belly: '#fff1d9', tail: 'long',  snout: 'whisker', extras: ['tailCurl'], prop: 'bell' },
    dog:      { ears: 'floppy',  earInner: '#f0cfae', belly: '#fff0dc', tail: 'short', snout: 'muzzle',  extras: ['wag'], prop: 'scarf' },
    penguin:  { ears: 'tuft',    earInner: '#5b81ab', belly: '#ffffff', tail: 'none',  snout: 'beak',    extras: ['wings', 'waddle'], prop: 'knit' },
    panda:    { ears: 'round',   earInner: '#3a3a3a', belly: '#ffffff', tail: 'puff',  snout: 'muzzle',  extras: ['eyepatch'], prop: 'bamboo' },
    fox:      { ears: 'pointy',  earInner: '#ffd6b3', belly: '#fff2e4', tail: 'bushy', snout: 'snoutW',  extras: ['tipEar', 'sleepy'], prop: '' },
    owl:      { ears: 'tuft',    earInner: '#a88e76', belly: '#f0e3d2', tail: 'short', snout: 'beak',    extras: ['faceDisc', 'wings', 'owlGlasses'], prop: 'glasses' },
    otter:    { ears: 'round',   earInner: '#b08c6c', belly: '#f1dcc6', tail: 'long',  snout: 'whisker', extras: [], prop: '' },
    duck:     { ears: 'tuft',    earInner: '#f7c95e', belly: '#fffbe0', tail: 'short', snout: 'bill',    extras: ['wings'], prop: '' },
    koala:    { ears: 'biground',earInner: '#e6e9ee', belly: '#e9edf1', tail: 'none',  snout: 'bigNose', extras: [], prop: '' },
    squirrel: { ears: 'pointy',  earInner: '#f2c4a0', belly: '#fbe6d2', tail: 'curly', snout: 'snoutW',  extras: ['buck', 'tuftTop'], prop: 'acorn' },
    frog:     { ears: 'none',    earInner: '#9fd48a', belly: '#f4fbe6', tail: 'none',  snout: 'wide',    extras: ['eyeStalk'], prop: 'umbrella' },
    deer:     { ears: 'long',    earInner: '#f5d8c2', belly: '#fff4e4', tail: 'puff',  snout: 'bigNose', extras: ['antler', 'longLegs'], prop: 'crown' },
    wolf:     { ears: 'pointy',  earInner: '#c9c2d6', belly: '#eef0f4', tail: 'bushy', snout: 'snoutW',  extras: ['cheekFur', 'sadBrow'], prop: 'muffler' }
  };

  // Hero furniture micro-details toggle table (team Muse can add per-item overrides)
  const H3_HERO = {
    'bed_030': { clouds: true, crown: true, stars: true, glow: true },
    'bed_025': { crown: true, drapes: true, gold: true },
    'bed_019': { drapes: true, tuft: true, gold: true },
    'LOB01':   { bell: true, monitor: true, marbleTop: true },
    'LOB07':   { crystals: true, candles: 8 },
    'BAR05':   { glow: true },
    'SPA03':   { steam: true, cedar: true },
    'COM06':   { antenna: true, blush: true }
  };
