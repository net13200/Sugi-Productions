(() => {
  "use strict";
  const films = [...document.querySelectorAll(".film")];
  const here = () => location.origin + location.pathname;

  // ---------- Posters: pencil first, colour when they come into view ----------
  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const eye = new IntersectionObserver((seen) => seen.forEach((s) => {
      if (!s.isIntersecting) return;
      eye.unobserve(s.target);
      const images = [...s.target.querySelectorAll("img")]; // wait for both pictures, so the painting is seen
      Promise.all(images.map((i) => i.decode().catch(() => {}))).then(() => s.target.closest(".film").classList.remove("is-drawn"));
    }), { threshold: 0.45 });
    films.forEach((f) => { f.classList.add("is-drawn"); eye.observe(f.querySelector(".screen")); });
  }

  // ---------- The cinema. Each film has an address (#its-id), so Back closes it and links can be shared ----------
  const cinema = document.getElementById("cinema");
  const player = document.getElementById("cinema-video");
  const title = document.getElementById("cinema-title");
  const error = document.getElementById("cinema-error");
  let pushed = false;

  function show(film, play) {
    title.innerHTML = film.querySelector("h2").innerHTML.replace(/<small>.*<\/small>/, "");
    error.hidden = true;
    player.poster = film.querySelector(".colour").src;
    const tall = film.dataset.videoTall && window.matchMedia("(max-aspect-ratio: 1/1)").matches;
    player.src = tall ? film.dataset.videoTall : film.dataset.video;
    if (!cinema.open) cinema.showModal();
    if (play) player.play().catch(() => {}); // the controls are there if the browser wants a tap first
  }
  function hide() {
    player.pause();
    player.removeAttribute("src");
    player.load();
    if (cinema.open) cinema.close();
  }
  const current = () => films.find((f) => "#" + f.id === location.hash);
  function follow() {
    const film = current();
    if (film) show(film, true); else hide();
  }

  if (typeof cinema.showModal === "function") {
    document.addEventListener("click", (e) => {
      const btn = e.target.closest(".screen, .watch");
      if (!btn || e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      const film = btn.closest(".film");
      pushed = true;
      history.pushState(null, "", "#" + film.id);
      show(film, true);
    });
    cinema.addEventListener("close", () => {
      if (!current()) return; // closed by Back
      if (pushed) history.back(); else { history.replaceState(null, "", here()); hide(); }
      pushed = false;
    });
    document.getElementById("cinema-close").addEventListener("click", () => cinema.close());
    player.addEventListener("error", () => { if (player.getAttribute("src")) error.hidden = false; });
    window.addEventListener("popstate", follow);
    if (current()) follow();
  } else {
    document.querySelectorAll(".watch").forEach((b) => b.remove()); // the posters are plain links to the videos
  }

  // ---------- Sharing ----------
  const toast = document.getElementById("toast");
  let timer;
  function say(msg) {
    // A modal dialog covers the page, so the message has to be inside it.
    (cinema.open ? cinema : document.body).append(toast);
    toast.textContent = msg;
    requestAnimationFrame(() => toast.classList.add("is-visible"));
    clearTimeout(timer);
    timer = setTimeout(() => toast.classList.remove("is-visible"), 2400);
  }
  async function share(url, name) {
    if (navigator.share) {
      try { await navigator.share({ title: name, url }); return; } catch (err) { if (err && err.name === "AbortError") return; }
    }
    try { await navigator.clipboard.writeText(url); say("Link copied"); } catch { say(url); }
  }
  document.getElementById("share-btn").addEventListener("click", () => share(here(), "Sugi Productions"));
  document.getElementById("cinema-share").addEventListener("click", () => share(here() + location.hash, title.textContent.trim()));
  if (navigator.share) document.getElementById("cinema-share").textContent = "Share";
})();
