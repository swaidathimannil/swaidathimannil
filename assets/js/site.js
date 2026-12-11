/* Swaid Athimannil — progressive enhancements.
   Everything here is optional: the page reads and navigates fully without it. */
(() => {
  const root = document.documentElement;
  root.classList.add("js");

  const nav = document.getElementById("site-nav");
  const toggle = document.querySelector("[data-menu-toggle]");
  const drawer = document.getElementById("nav-drawer");
  const sticky = document.getElementById("sticky-cta");
  const motionOK = !window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ── Mobile drawer ──────────────────────────────────────────────── */
  const setDrawer = (open) => {
    if (!toggle || !drawer) return;
    drawer.hidden = !open;
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    document.body.style.overflow = open ? "hidden" : "";
  };
  if (toggle && drawer) {
    toggle.addEventListener("click", () => setDrawer(drawer.hidden));
    drawer.addEventListener("click", (event) => {
      if (event.target.closest("a")) setDrawer(false);
    });
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && !drawer.hidden) {
        setDrawer(false);
        toggle.focus();
      }
    });
    const wide = window.matchMedia("(min-width: 961px)");
    if (wide.addEventListener) wide.addEventListener("change", (e) => e.matches && setDrawer(false));
    else wide.addListener((e) => e.matches && setDrawer(false));
  }

  /* ── Scroll state: nav shadow, active section, sticky CTA ───────── */
  const navLinks = [...document.querySelectorAll(".nav__links a")];
  const sections = navLinks
    .map((link) => document.querySelector(link.getAttribute("href")))
    .filter(Boolean);
  let ticking = false;

  const onScroll = () => {
    ticking = false;
    const y = window.scrollY;
    if (nav) nav.classList.toggle("is-scrolled", y > 24);
    let current = "";
    for (const section of sections) {
      if (section.getBoundingClientRect().top <= 140) current = section.id;
    }
    navLinks.forEach((link) => {
      if (link.getAttribute("href") === `#${current}`) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    });
    // Show the mobile CTA only after the hero, and hide it near the follow block.
    if (sticky) {
      const follow = document.getElementById("follow");
      const followTop = follow ? follow.getBoundingClientRect().top : Infinity;
      const showSticky = y > window.innerHeight * 0.9 && followTop > window.innerHeight;
      sticky.classList.toggle("is-visible", showSticky);
      if (showSticky) sticky.removeAttribute("inert");
      else sticky.setAttribute("inert", "");
    }
  };
  const requestScroll = () => {
    if (!ticking) {
      ticking = true;
      requestAnimationFrame(onScroll);
    }
  };
  window.addEventListener("scroll", requestScroll, { passive: true });
  window.addEventListener("resize", requestScroll, { passive: true });
  onScroll();

  /* ── Reveal on scroll ───────────────────────────────────────────── */
  const reveals = [...document.querySelectorAll(".reveal")];
  if (motionOK && "IntersectionObserver" in window) {
    const io = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-in");
            io.unobserve(entry.target);
          }
        }
      },
      { rootMargin: "0px 0px -8% 0px", threshold: 0.08 }
    );
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("is-in"));
  }

  /* ── Year in the footer ─────────────────────────────────────────── */
  const year = document.getElementById("year");
  if (year) year.textContent = String(new Date().getFullYear());

  /* ── Hero: settle the initial paint state ───────────────────────── */
  requestAnimationFrame(() => document.body.classList.remove("is-loading"));
})();
