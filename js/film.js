/* Honey films (honey page): each plays while it is on screen and stays on its poster
   for reduced motion or Save-Data. Each has a button to pause or play it. */
(function () {
  "use strict";
  var calm = (window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches) ||
    (navigator.connection && navigator.connection.saveData);

  document.querySelectorAll("[data-film]").forEach(function (film) {
    var video = film.querySelector("video");
    var btn = film.querySelector(".film__toggle");
    var on = !calm;   // false once the visitor pauses it, or from the start when motion is reduced
    var seen = false; // true while the film is on (or near) the screen
    video.muted = true;

    function sync() {
      if (on && seen) {
        var p = video.play();
        if (p && p.catch) p.catch(function () {});
      } else if (!video.paused) {
        video.pause();
      }
    }
    function showState() {
      var playing = !video.paused;
      btn.classList.toggle("is-playing", playing);
      btn.setAttribute("aria-label", playing ? "Pause the video" : "Play the video");
    }
    video.addEventListener("play", showState);
    video.addEventListener("pause", showState);
    btn.addEventListener("click", function () {
      on = video.paused;
      if (on) seen = true;
      sync();
    });
    btn.hidden = false;

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        seen = entries[entries.length - 1].isIntersecting;
        sync();
      }, { rootMargin: "120px 0px" }).observe(film);
    } else {
      seen = true;
      sync();
    }
  });
})();
