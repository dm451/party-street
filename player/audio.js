// Sound effects are synthesized; the music is the recorded soundtrack below.
let ac,
  master,
  noise,
  mute = false,
  audioBlocked = false,
  jukeboxSlot = "",
  jukeboxPaused = false;
function ensureAudio() {
  try {
    if (!ac) {
      ac = new AudioContext();
      master = ac.createGain();
      master.connect(ac.destination);
      noise = ac.createBuffer(1, Math.ceil(ac.sampleRate * 0.25), ac.sampleRate);
      const d = noise.getChannelData(0);
      for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    }
    master.gain.value = mute ? 0 : 0.85;
    if (ac.state === "suspended") ac.resume().catch(() => {});
  } catch {}
}
function tryPlay(el) {
  const p = el.play();
  if (p && p.catch)
    p.then(() => (audioBlocked = false)).catch((error) => {
      // Changing tracks cancels an outstanding play without revoking audio.
      if (error.name === "NotAllowedError") audioBlocked = true;
    });
}
function unlock() {
  ensureAudio();
  if (mode === "movie" && video.muted && !mute) video.muted = false;
  if (jukeboxSlot) return;
  if (!want || document.hidden) return;
  if (bgmSong !== want && (bgm.paused || bgm.volume < 0.03)) {
    if (!songReady(want)) return;
    setSong(want);
    bgm.volume = loud * 0.85;
  }
  if (bgm.paused) tryPlay(bgm);
}
for (const ev of ["pointerdown", "keydown", "touchstart"])
  addEventListener(ev, () => unlock(), { capture: true, passive: true });
function tone(
  m,
  len = 0.1,
  type = "triangle",
  v = 0.08,
  delay = 0,
  end = null,
) {
  if (!master || mute || document.hidden) return;
  const t = ac.currentTime + delay,
    f = (n) => 440 * 2 ** ((n - 69) / 12);
  const o = type === "noise" ? ac.createBufferSource() : ac.createOscillator(),
    g = ac.createGain();
  if (type === "noise") o.buffer = noise;
  else {
    o.type = type;
    o.frequency.setValueAtTime(f(m), t);
    if (end !== null) o.frequency.exponentialRampToValueAtTime(f(end), t + len);
  }
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(v, t + 0.008);
  g.gain.exponentialRampToValueAtTime(0.0001, t + len);
  o.connect(g);
  g.connect(master);
  o.start(t);
  o.stop(t + len + 0.02);
}
// One attack can connect with several targets on the same simulation tick.
// Stacking identical in-phase impacts can clip even when a single one is quiet.
let lastStrike = -1;
function sound(id) {
  if (id === "strike") {
    if (now === lastStrike) return;
    lastStrike = now;
  }
  ensureAudio();
  if (id === "sting" && music["23"]) return jingle("23");
  if (id === "tick") {
    tone(73, 0.065, "triangle", 0.09, 0, 79);
  } else if (id === "knock") {
    // Punchy hollow wooden door knock + knuckle slap + soft echo so it cuts through clearly
    tone(56, 0.14, "triangle", 0.55, 0, 40);
    tone(68, 0.06, "square", 0.22, 0, 48);
    tone(0, 0.035, "noise", 0.22, 0);
    tone(54, 0.09, "sine", 0.26, 0.055, 42);
  } else if (id === "strike") {
    tone(62, 0.11, "triangle", 0.24, 0, 38);
    tone(0, 0.05, "noise", 0.09);
  } else if (id === "dash") {
    tone(0, 0.14, "noise", 0.06);
    tone(68, 0.11, "sine", 0.09, 0, 84);
  } else if (id === "hit") {
    tone(52, 0.17, "triangle", 0.28, 0, 26);
    tone(0, 0.13, "noise", 0.11);
  } else if (id === "slash") {
    tone(0, 0.085, "noise", 0.08);
    tone(64, 0.1, "triangle", 0.19, 0, 82);
  } else if (id === "step") {
    tone(48 + Math.floor(Math.random() * 4), 0.035, "triangle", 0.07, 0, 38);
    tone(0, 0.02, "noise", 0.035);
  } else if (id === "bark") {
    // Playful sharp dog double-bark (Mitzi!)
    tone(66, 0.08, "sawtooth", 0.16, 0, 56);
    tone(0, 0.05, "noise", 0.09, 0);
    tone(69, 0.09, "sawtooth", 0.19, 0.16, 54);
    tone(0, 0.05, "noise", 0.09, 0.16);
  } else if (id === "hug") {
    tone(50, 0.18, "sine", 0.28, 0, 68);
    tone(72, 0.16, "triangle", 0.18, 0.04, 84);
    tone(0, 0.06, "noise", 0.08, 0);
  } else if (id === "goat_charge") {
    // Snorting hoof scrape warning
    tone(0, 0.12, "noise", 0.11, 0);
    tone(47, 0.18, "sawtooth", 0.14, 0.05, 53);
    tone(43, 0.14, "triangle", 0.16, 0.16, 39);
  } else if (id === "goat_bleat") {
    // Vibrato goat bleat
    [0, 0.05, 0.1, 0.15, 0.2].forEach((d, i) =>
      tone(66 + (i % 2 ? 2 : -1), 0.07, "sawtooth", 0.13, d, 64),
    );
    tone(61, 0.14, "triangle", 0.11, 0.23, 55);
  } else if (id === "goat_crash") {
    // Heavy fence crunch + dizzy star chimes
    tone(42, 0.24, "sawtooth", 0.28, 0, 24);
    tone(0, 0.16, "noise", 0.18, 0);
    [79, 83, 86, 83].forEach((n, i) => tone(n, 0.11, "sine", 0.12, 0.08 + i * 0.06));
  } else if (id === "missy_warn") {
    tone(74, 0.09, "square", 0.11, 0, 81);
    tone(79, 0.12, "triangle", 0.14, 0.08, 86);
  } else if (id === "volley_warn") {
    tone(78, 0.08, "square", 0.1, 0, 84);
    tone(82, 0.1, "square", 0.1, 0.1, 88);
  } else if (id === "volley_slam") {
    tone(44, 0.25, "sawtooth", 0.28, 0, 22);
    tone(0, 0.15, "noise", 0.16, 0);
    tone(60, 0.08, "square", 0.11, 0, 42);
  } else if (id === "reflect") {
    tone(84, 0.12, "triangle", 0.22, 0, 96);
    tone(91, 0.18, "sine", 0.18, 0.04, 100);
  } else if (id === "combo") {
    [64, 68, 71, 76, 83].forEach((n, i) => tone(n, 0.22, "triangle", 0.2, 0.04 * i));
    tone(0, 0.1, "noise", 0.12, 0.06);
  } else if (id === "phase") {
    [48, 55, 60, 67].forEach((n, i) => tone(n, 0.55, "sawtooth", 0.1, 0.05 * i, n - 1));
    tone(36, 0.7, "sine", 0.24, 0, 29);
  } else if (id === "highfive") {
    tone(0, 0.045, "noise", 0.26, 0);
    tone(76, 0.09, "triangle", 0.2, 0, 84);
  } else if (id === "zoom") {
    tone(43, 0.45, "sawtooth", 0.12, 0, 38);
    tone(50, 0.5, "triangle", 0.14, 0.05, 45);
    tone(55, 0.65, "sawtooth", 0.08, 0.12, 50);
  } else if (id === "bell")
    [76, 83, 88].forEach((n, i) => tone(n, 0.5, "sine", 0.2, 0.1 * i));
  else if (id === "win")
    [60, 64, 67, 72, 76, 79, 84].forEach((n, i) =>
      tone(n, 0.65, "triangle", 0.26, 0.08 * i),
    );
  else if (id === "sting")
    [45, 44, 38].forEach((n, i) =>
      [0, 7, 12].forEach((k) =>
        tone(n + k, i === 2 ? 1.7 : 0.35, "sawtooth", 0.09, i * 0.3),
      ),
    );
  else if (id === "ring")
    [0, 0.13, 0.26, 0.39].forEach((i) => tone(86, 0.15, "square", 0.09, i, 92));
  else tone(73, 0.09, "square", 0.06, 0, 79);
}
// The recorded soundtrack. build.py lists game/audio by slot number
// ("4 - Dylan's House - Song.mp3" is slot 4) and copies the files to
// dist/music/. A slot without a file keeps the song from the scene before it.
const music = data.music || {},
  bgm = new Audio(),
  sting = new Audio(),
  loud = 0.5;
let want = "",
  bgmSong = ""; // The song loaded in bgm, whose src may be a preloaded blob.
bgm.loop = true;
const questSlots = {
  24: "0-2",
  146: "8",
  186: "10",
  290: "12",
  349: "15",
  366: "17",
  375: "17",
  385: "19",
  420: "19",
  458: "19",
  522: "21",
  552: "21-2",
};
// Talk scenes: each slot runs up to (not including) the cue beside it.
const sceneSlots = [
  [27, "0-2"], // Dylan's house: pre-minigame dialogue & McMartin pizza minigame
  [64, "6"], // Pizza dialogue (silenced below)
  [129, "4"], // Mary's house & Frisket reveal (Counting Stars)
  [182, "7"], // Cuenca streets, knocking at Missy's (empty: the song before plays on)
  [186, "9"], // Arrival at Missy's
  [274, "10"], // The yard conversation (silenced below)
  [320, "11"], // airport
  [353, "14"], // plane and Perth
  [379, "16"], // the bush and the farm
  [463, "18"], // Frisket's dark house
  [554, "20"], // the den
  [Infinity, "22"], // ending and epilogue
];
const musicUrl = (slot) => "music/" + encodeURIComponent(music[slot]);
// Online, songs download whole before they play, so a slow connection can't
// make them cut in and out. They arrive one at a time, most urgent first, and
// ahead of their scenes. Local files start at once and need none of this.
const songBlobs = {},
  songFailed = {};
let songQueue = [],
  songJob = null;
function fetchSongs(urls) {
  if (location.protocol === "file:") return;
  songQueue = [...new Set(urls)].filter(
    (u) => u && !songBlobs[u] && !songFailed[u],
  );
  // Whatever is downloading gives way to a song that is needed sooner.
  if (songJob && songQueue.length && songQueue[0] !== songJob.url) {
    songJob.abort.abort();
    songJob = null;
  }
  nextSong();
}
async function nextSong() {
  if (songJob || !songQueue.length) return;
  const url = songQueue.shift(),
    job = (songJob = { url, abort: new AbortController() });
  try {
    const r = await fetch(url, { signal: job.abort.signal });
    if (!r.ok) throw Error(r.status);
    songBlobs[url] = URL.createObjectURL(await r.blob());
  } catch {
    // Stream it instead if it can't be fetched.
    if (!job.abort.signal.aborted) songFailed[url] = true;
  }
  if (songJob === job) {
    songJob = null;
    nextSong();
  }
}
const songReady = (url) =>
  location.protocol === "file:" || !!songBlobs[url] || !!songFailed[url];
function setSong(url) {
  bgmSong = url;
  bgm.src = songBlobs[url] || url;
}
// The song playing now, then the ones coming up.
function fetchAhead() {
  const intro = ["0-1", "0-2"].filter((k) => music[k]).map(musicUrl);
  if (mode === "title")
    return fetchSongs([want, save.cue ? songFor(save.cue) : "", ...intro]);
  if (mode === "end") return fetchSongs([want]);
  const here = songFor(cue),
    ahead = new Set();
  for (let i = events.indexOf(cue) + 1; i < events.length && ahead.size < 2; i++) {
    const url = songFor(events[i]);
    if (url && url !== here) ahead.add(url);
  }
  fetchSongs([want, ...(introPlaying ? intro : []), ...ahead]);
}
function jingle(slot) {
  sting.src = musicUrl(slot);
  sting.muted = mute;
  sting.volume = loud;
  sting.play().catch(() => {});
}
const slotOf = (id) =>
  questSlots[id] || sceneSlots.find(([end]) => id < end)[1];
// The song for a cue: its own slot's, or else the nearest earlier scene's.
function songFor(id) {
  for (let i = events.indexOf(id); i >= 0; i--)
    if (music[slotOf(events[i])]) return musicUrl(slotOf(events[i]));
  return "";
}
function soundtrackList() {
  // In the order the songs play. A new slot must be added here or it sorts last.
  const order = ["0", "1", "4", "7", "8", "10", "12", "11", "15", "16", "17", "18", "19", "20", "21", "21-2"];
  const hidden = new Set(["0-1", "0-2"]);
  const keys = [
    ...order.filter((k) => music[k]),
    ...Object.keys(music).filter((k) => !order.includes(k) && !hidden.has(k)).sort(),
  ];
  return keys.map((slot) => {
    const clean = music[slot].replace(/\s*\(LUFS-16[^)]*\)\.mp3$/i, "");
    const parts = clean.split(" - ");
    return {
      slot,
      scene: parts[1] || "Track " + slot,
      title: parts.slice(2).join(" - ") || clean,
    };
  });
}
// Gapless Intro -> Main looping player for the new Cuenca intro ("Island in The Sun").
let introGain = null,
  introNodes = [],
  introLoad = null,
  introEl1 = null,
  introEl2 = null,
  introPlaying = false;
function stopIntroMusic() {
  introPlaying = false;
  for (const s of introNodes) {
    try { s.stop(); } catch {}
  }
  introNodes = [];
  if (introEl1) { introEl1.pause(); introEl1.currentTime = 0; }
  if (introEl2) { introEl2.pause(); introEl2.currentTime = 0; }
}
// Fetched and decoded from the title screen, so New game starts on the beat.
function loadIntroMusic() {
  if (!music["0-1"] || !music["0-2"] || location.protocol === "file:")
    return Promise.reject(Error("no intro buffers"));
  introLoad ??= Promise.all(
    ["0-1", "0-2"].map(async (slot) => {
      const url = musicUrl(slot);
      while (!songReady(url)) await new Promise((done) => setTimeout(done, 50));
      const r = await fetch(songBlobs[url] || url);
      if (!r.ok) throw Error(r.status);
      return new OfflineAudioContext(2, 1, 44100).decodeAudioData(
        await r.arrayBuffer(),
      );
    }),
  ).catch((err) => {
    introLoad = null;
    throw err;
  });
  return introLoad;
}
async function playIntroMusic() {
  stopIntroMusic();
  want = "";
  bgm.pause();
  bgm.volume = 0;
  if (!music["0-1"] || !music["0-2"]) return;
  introPlaying = true;
  fetchSongs(["0-1", "0-2"].map(musicUrl));
  ensureAudio();
  if (ac && location.protocol !== "file:") {
    try {
      const introBufs = await loadIntroMusic();
      if (ac.state === "suspended") await ac.resume();
      if (!introPlaying) return;
      introGain = introGain || ac.createGain();
      introGain.gain.value = mute ? 0 : loud;
      introGain.connect(ac.destination);
      const t0 = ac.currentTime + 0.03;
      const s1 = ac.createBufferSource();
      s1.buffer = introBufs[0];
      s1.connect(introGain);
      const s2 = ac.createBufferSource();
      s2.buffer = introBufs[1];
      s2.loop = true;
      s2.connect(introGain);
      // If the download was slow, join partway so the song stays with the pictures.
      const left = introBufs[0].duration - introTime / 60;
      if (mode === "intro" && left > 0) {
        s1.start(t0, introTime / 60);
        s2.start(t0 + left);
      } else s2.start(t0);
      introNodes = [s1, s2];
      return;
    } catch {}
  }
  // Fallback for file:// where fetch() is blocked by CORS
  if (!introPlaying) return;
  introEl1 = introEl1 || new Audio(musicUrl("0-1"));
  introEl2 = introEl2 || new Audio(musicUrl("0-2"));
  introEl2.loop = true;
  introEl2.preload = "auto";
  introEl2.load();
  introEl1.muted = introEl2.muted = mute;
  introEl1.volume = introEl2.volume = loud;
  introEl1.currentTime = 0;
  introEl2.currentTime = 0;
  introEl1.onended = () => {
    if (introPlaying) introEl2.play().catch(() => {});
  };
  introEl1.play().catch(() => {});
}
function jukeboxToggle(slot) {
  ensureAudio();
  if (jukeboxSlot === slot) {
    jukeboxPaused = !jukeboxPaused;
    if (!jukeboxPaused) return bgmSong === want && tryPlay(bgm);
    bgm.pause();
    return;
  }
  jukeboxPaused = false;
  jukeboxSlot = slot;
  want = musicUrl(slot);
  bgm.muted = mute;
  fetchSongs([want]);
  if (!songReady(want)) return bgm.pause(); // It starts once it arrives.
  setSong(want);
  bgm.volume = loud;
  tryPlay(bgm);
}
function jukeboxStop() {
  if (!jukeboxSlot) return;
  jukeboxSlot = "";
  jukeboxPaused = false;
  score("title");
}
function score(id) {
  chooseSong(id);
  if (mode === "title") loadIntroMusic().catch(() => {});
  fetchAhead();
}
function chooseSong(id) {
  if (id === "") {
    // A cleared or failed challenge plays its jingle over the song. The
    // film has its own soundtrack, so the music stops for it.
    if (mode === "lost" && music["3"]) jingle("3");
    else if (mode === "game" && music["2"]) jingle("2");
    else if (mode === "movie") {
      stopIntroMusic();
      want = "";
    }
    return;
  }
  // Keep seamless Island in The Sun (Main) playing continuously from intro through cue 16..24!
  if (introPlaying && cue >= 16 && cue <= 24) {
    want = "";
    bgm.pause();
    return;
  }
  stopIntroMusic();
  if (
    mode === "talk" &&
    ((cue >= 27 && cue < 64) ||
      (cue >= 189 && cue < 274) ||
      (cue >= 274 && cue < 290) ||
      (cue >= 330 && cue < 349) ||
      (cue >= 554 && cue < 596))
  ) {
    want = "";
    bgm.pause();
    bgm.volume = 0;
    sting.pause();
    return;
  }
  want =
    mode === "end"
      ? music["0-2"]
        ? musicUrl("0-2")
        : music["1"]
          ? musicUrl("1")
          : ""
      : mode === "title"
        ? music["1"]
          ? musicUrl("1")
          : ""
        : songFor(cue);
  if (mode === "talk") bgm.volume = Math.min(bgm.volume, loud * 0.72);
  unlock();
}
// Crossfade by hand: fade the old song out, swap, fade the new one in.
// Quieter while paused or under a stinger; silent in a hidden tab.
setInterval(() => {
  const silent = mute || document.hidden;
  bgm.muted = sting.muted = silent;
  if (introGain) {
    const iv = silent ? 0 : loud * (mode === "talk" ? 0.72 : 1) * (paused ? 0.35 : 1);
    introGain.gain.value = iv;
  }
  if (introEl1) introEl1.muted = silent;
  if (introEl2) {
    introEl2.muted = silent;
    introEl2.volume = loud * (mode === "talk" ? 0.72 : 1) * (paused ? 0.35 : 1);
  }
  if (document.hidden || jukeboxPaused) return bgm.pause();
  if (bgmSong !== want) {
    if (bgm.paused || bgm.volume < 0.03) {
      if (want && !songReady(want)) bgm.pause();
      else if (want) {
        setSong(want);
        bgm.volume = 0;
        bgm.play().catch(() => {});
      } else {
        bgm.pause();
        bgm.removeAttribute("src");
        bgmSong = "";
      }
    } else bgm.volume = Math.max(0, bgm.volume - 0.04);
    return;
  }
  if (!want) return;
  if (bgm.paused && !audioBlocked && !bgm.error) tryPlay(bgm);
  const target =
    loud *
    (mode === "talk" ? 0.72 : 1) *
    (paused ? 0.35 : 1) *
    (sting.paused ? 1 : 0.25);
  bgm.volume = Math.min(
    1,
    Math.max(
      0,
      bgm.volume +
        Math.sign(target - bgm.volume) *
          Math.min(0.03, Math.abs(target - bgm.volume)),
    ),
  );
}, 40);
