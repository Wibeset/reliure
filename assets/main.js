// Home: the phone on the right shows the screen of the last section whose top has passed the middle of the window.
// Beside it, one dot per screen: the current one is marked, and a click scrolls to that screen's section.
(() => {
  const preview = document.querySelector(".preview");
  const shots = [...document.querySelectorAll(".preview img[data-screen]")];
  const sections = [...document.querySelectorAll("section[data-screen]")];
  if (!preview || !shots.length || !sections.length) return;

  // The dots, labelled with each screenshot's description.
  const nav = document.createElement("nav");
  nav.className = "screens";
  nav.setAttribute("aria-label", ({ fr: "Écrans", es: "Pantallas" })[document.documentElement.lang] || "Screens");
  const dots = shots.map((img) => {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.screen = img.dataset.screen;
    button.setAttribute("aria-label", img.alt);
    button.title = img.alt;
    button.addEventListener("click", () => {
      const target = sections.find((s) => s.dataset.screen === img.dataset.screen);
      const smooth = !matchMedia("(prefers-reduced-motion: reduce)").matches;
      if (target === sections[0]) scrollTo({ top: 0, behavior: smooth ? "smooth" : "auto" });
      else target.scrollIntoView({ block: "center", behavior: smooth ? "smooth" : "auto" });
    });
    nav.append(button);
    return button;
  });
  preview.append(nav);

  let current = null;
  const update = () => {
    const middle = innerHeight / 2;
    let name = sections[0].dataset.screen;
    for (const s of sections) if (s.getBoundingClientRect().top <= middle) name = s.dataset.screen;
    if (name === current) return;
    current = name;
    shots.forEach((img) => img.classList.toggle("is-active", img.dataset.screen === name));
    dots.forEach((dot) => dot.setAttribute("aria-current", String(dot.dataset.screen === name)));
  };

  let queued = false;
  const onScroll = () => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => { queued = false; update(); });
  };
  addEventListener("scroll", onScroll, { passive: true });
  addEventListener("resize", onScroll);
  update();
})();

// Home: the phone beside the six screens shows the one being read — the last step whose top has passed the middle
// of the window — or the one whose title was clicked. The step lights up in its colour, the halo behind the phone
// takes it too, and a column of dots against the phone shows where you are and jumps to a screen.
(() => {
  const phone = document.querySelector(".phone");
  const steps = [...document.querySelectorAll(".step[data-screen]")];
  const shots = [...document.querySelectorAll(".phone img[data-screen]")];
  if (!phone || !steps.length || !shots.length) return;

  const dots = document.createElement("nav");
  dots.className = "dots";
  dots.setAttribute("aria-label", phone.dataset.dots || "Screens");
  const buttons = steps.map((step) => {
    const button = document.createElement("button");
    button.type = "button";
    button.style.setProperty("--c", step.style.getPropertyValue("--c"));
    button.setAttribute("aria-label", step.querySelector("h3").textContent);
    button.addEventListener("click", () => show(step.dataset.screen, true));
    dots.append(button);
    return button;
  });
  phone.querySelector(".phone-stage").append(dots);

  let current = null;
  // A click holds its screen until the reader scrolls on, so the step it picked isn't replaced at once.
  let held = false;
  let lastY = scrollY;
  const show = (name, hold = false) => {
    held = hold;
    if (hold) lastY = scrollY;
    if (name === current) return;
    current = name;
    steps.forEach((step, i) => {
      const on = step.dataset.screen === name;
      step.classList.toggle("is-active", on);
      buttons[i].setAttribute("aria-current", String(on));
      if (on) phone.style.setProperty("--halo", step.dataset.halo);
    });
    shots.forEach((img) => img.classList.toggle("is-active", img.dataset.screen === name));
  };

  steps.forEach((step) => step.querySelector("button").addEventListener("click", () => show(step.dataset.screen, true)));

  const fromScroll = () => {
    const middle = innerHeight / 2;
    let name = steps[0].dataset.screen;
    for (const step of steps) if (step.getBoundingClientRect().top <= middle) name = step.dataset.screen;
    show(name);
  };

  let queued = false;
  addEventListener("scroll", () => {
    if (held && Math.abs(scrollY - lastY) < 80) return;
    lastY = scrollY;
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => { queued = false; fromScroll(); });
  }, { passive: true });
  addEventListener("resize", fromScroll);
  fromScroll();
})();
