(() => {
  "use strict";

  // First visit: the logo film plays full screen and dissolves into the header, which is its last frame. Browsers only let it start
  // muted, so there is a sound button. Parts of it flicker, so Skip is there from the start, and it never starts by itself for people
  // who ask for less motion (or less data). "Play the logo" in the header plays it again, with sound.
  const KEY = "sugi-productions-logo-seen-1"; // raise the number when a new logo film should play once for everyone
  const intro = document.getElementById("intro");
  const video = document.getElementById("intro-video");
  const skip = document.getElementById("intro-skip");
  const sound = document.getElementById("intro-sound");
  let back = null;

  const seen = () => { try { return localStorage.getItem(KEY) === "1"; } catch { return false; } };
  const remember = () => { try { localStorage.setItem(KEY, "1"); } catch { /* private mode */ } };
  function label() {
    sound.textContent = video.muted ? "Tap for sound" : "Sound on";
    sound.setAttribute("aria-pressed", String(!video.muted));
  }

  function open(withSound) {
    back = document.activeElement;
    intro.hidden = false;
    intro.classList.remove("is-hidden");
    document.documentElement.classList.add("intro-open");
    const src = window.matchMedia("(min-aspect-ratio: 1/1)").matches ? video.dataset.srcWide : video.dataset.src;
    if (video.getAttribute("src") !== src) video.src = src;
    video.currentTime = 0;
    video.muted = !withSound;
    label();
    intro.focus({ preventScroll: true });
    video.play().catch(() => {
      if (video.muted) return close();
      video.muted = true; // sound refused: try without
      label();
      video.play().catch(close);
    });
  }
  function close() {
    if (intro.hidden || intro.classList.contains("is-hidden")) return;
    remember();
    intro.classList.add("is-hidden");
    document.documentElement.classList.remove("intro-open");
    if (back && back.focus) back.focus({ preventScroll: true });
    setTimeout(() => { intro.hidden = true; video.pause(); }, 700);
  }

  skip.addEventListener("click", close);
  video.addEventListener("ended", close);
  video.addEventListener("error", close);
  sound.addEventListener("click", () => {
    video.muted = !video.muted;
    if (!video.muted && video.currentTime < 6) video.currentTime = 0; // hear it from the start
    label();
  });
  document.addEventListener("keydown", (e) => {
    if (intro.hidden) return;
    if (e.key === "Escape") close();
    if (e.key === "Tab") { e.preventDefault(); (document.activeElement === skip ? sound : skip).focus(); }
  });
  document.addEventListener("click", (e) => { if (e.target.closest("#logo-btn")) open(true); });

  const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const saveData = navigator.connection && navigator.connection.saveData;
  // Someone who follows a link to one film came for that film.
  if (!seen() && !calm && !saveData && !location.hash) open(false);
})();
