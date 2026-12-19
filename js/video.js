/* Coffee videos (coffee page + coffee product pages). They have a voiceover, so they never
   autoplay: a Play button starts one with sound and native controls, and starting one
   pauses any other. Without this script the native controls in the markup still work. */
(function () {
  "use strict";
  var boxes = [].slice.call(document.querySelectorAll("[data-video]"));
  var videos = boxes.map(function (box) { return box.querySelector("video"); });

  boxes.forEach(function (box, i) {
    var video = videos[i];
    var btn = box.querySelector(".cvideo__play");

    function rest() { video.controls = false; btn.hidden = false; }
    rest();

    btn.addEventListener("click", function () {
      video.controls = true;
      btn.hidden = true;
      video.focus({ preventScroll: true });
      var p = video.play();
      if (p && p.catch) p.catch(rest);
    });
    video.addEventListener("play", function () {
      video.controls = true;
      btn.hidden = true;
      videos.forEach(function (other) { if (other !== video && !other.paused) other.pause(); });
    });
    // Back to the poster and the Play button once it has finished
    video.addEventListener("ended", function () { video.load(); rest(); });
  });
})();
