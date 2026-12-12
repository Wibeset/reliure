// The phone beside the words, on every page that has one: it shows the screen of the part being read — the last
// step (home page) or section (other pages) whose top has passed the middle of the window — or the one picked. The
// step lights up in its colour, the halo behind the phone takes the screen's colour, and a column of dots against
// the phone shows where you are and jumps to a screen.
(() => {
  const phone = document.querySelector(".phone");
  const shots = [...document.querySelectorAll(".phone img[data-screen]")];
  const steps = [...document.querySelectorAll(".step[data-screen], section[data-screen]")];
  if (!phone || !steps.length || !shots.length) return;

  // The halo's tint for each screen, the deeper shade of its feature's colour (Encre.swift).
  const HALO = { home: "#3d5f8c", update: "#16707c", statistics: "#8a6a10", bookcase: "#5b3fa6", year: "#a03366",
    milestones: "#4d7a1a", tropes: "#a03366", spice: "#9a3a2a", series: "#5b3fa6", nextread: "#4d7a1a" };
  const smooth = () => !matchMedia("(prefers-reduced-motion: reduce)").matches;

  // One dot per screen, in the order they come; a click shows it, and on the other pages scrolls to its section.
  const dots = document.createElement("nav");
  dots.className = "dots";
  dots.setAttribute("aria-label", phone.dataset.dots || "Screens");
  const buttons = shots.map((img) => {
    const name = img.dataset.screen;
    const step = steps.find((s) => s.dataset.screen === name);
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.screen = name;
    button.style.setProperty("--c", (step && step.style.getPropertyValue("--c")) || "var(--white)");
    button.setAttribute("aria-label", step && step.querySelector("h3 button") ? step.querySelector("h3").textContent : img.alt);
    button.addEventListener("click", () => {
      if (step && !step.matches(".step")) {
        if (step === steps[0]) scrollTo({ top: 0, behavior: smooth() ? "smooth" : "auto" });
        else step.scrollIntoView({ block: "center", behavior: smooth() ? "smooth" : "auto" });
      } else show(name, true);
    });
    dots.append(button);
    return button;
  });
  phone.querySelector(".phone-stage").append(dots);

  let current = null;
  // A click on a step holds its screen until the reader scrolls on, so it isn't replaced at once.
  let held = false;
  let lastY = scrollY;
  const show = (name, hold = false) => {
    held = hold;
    if (hold) lastY = scrollY;
    if (name === current) return;
    current = name;
    steps.forEach((step) => step.classList.toggle("is-active", step.dataset.screen === name));
    buttons.forEach((b) => b.setAttribute("aria-current", String(b.dataset.screen === name)));
    const step = steps.find((s) => s.dataset.screen === name);
    phone.style.setProperty("--halo", (step && step.dataset.halo) || HALO[name] || "#4a6a8c");
    shots.forEach((img) => img.classList.toggle("is-active", img.dataset.screen === name));
  };

  steps.forEach((step) => {
    const button = step.querySelector(":scope > h3 button");
    if (button) button.addEventListener("click", () => show(step.dataset.screen, true));
  });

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
