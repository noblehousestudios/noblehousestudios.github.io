// Things to find. Nothing here is needed to use the page.
(() => {
  const $ = (s) => document.querySelector(s);
  const say = $(".say");
  let hush;
  const speak = (text) => {
    say.textContent = text;
    clearTimeout(hush);
    hush = setTimeout(() => (say.textContent = ""), 3500);
  };
  const cycle = (lines) => {
    let n = 0;
    return () => speak(lines[n++ % lines.length]);
  };

  // The studio cat.
  $(".cat").addEventListener("click", cycle([
    "Prrrr.",
    "The cat opens one eye, then thinks better of it.",
    "Prrrrrrrr.",
    "Mrrp. That is quite enough.",
    "The cat has filed a bug report.",
  ]));

  // The skull on the bookcase.
  $(".skull").addEventListener("click", cycle([
    "The skull has seen six ages. It was not impressed by any of them.",
    "\"Heroes,\" says the skull. \"Brave. Wrong.\"",
    "The skull would like its candle back.",
  ]));

  // A launch: the old code on a keyboard, or five quick taps on the house.
  const launch = () => {
    if (document.querySelector(".rocket")) return;
    speak("Liftoff!");
    for (let i = 0; i < 3; i++) {
      const rocket = document.createElement("i");
      rocket.className = "rocket";
      rocket.style.setProperty("--from", `${15 + i * 30}vw`);
      rocket.style.animationDelay = `${i * 0.35}s`;
      rocket.addEventListener("animationend", () => rocket.remove());
      document.body.append(rocket);
    }
  };
  let taps = [];
  $(".logo").addEventListener("click", () => {
    const now = Date.now();
    taps = taps.filter((t) => now - t < 3000).concat(now);
    if (taps.length >= 5) { taps = []; launch(); }
  });

  // Say "quiet" and the stars go out, as they do in Cinder Reach.
  let dimmed;
  const quiet = () => {
    document.body.classList.add("quiet");
    speak("The Quiet is here. Somewhere, a salvage captain checks the fuel gauge.");
    clearTimeout(dimmed);
    dimmed = setTimeout(() => document.body.classList.remove("quiet"), 7000);
  };

  const code = "arrowup arrowup arrowdown arrowdown arrowleft arrowright arrowleft arrowright b a";
  let keys = [];
  let typed = "";
  addEventListener("keydown", (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    const key = e.key.toLowerCase();
    keys = keys.concat(key).slice(-10);
    if (keys.join(" ") === code) { keys = []; launch(); }
    if (key.length === 1) {
      typed = (typed + key).slice(-5);
      if (typed === "quiet") { typed = ""; quiet(); }
    }
  });

  console.log("%cYou looked under the floorboards. There are four things to find: one purrs, one grins, one flies, one goes quiet.", "color:#ffd976;background:#1c1236;padding:6px 10px");
})();
