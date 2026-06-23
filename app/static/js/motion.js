const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

function prepareReveal() {
  const targets = document.querySelectorAll([
    ".page-art-hero",
    ".awww-title",
    ".awww-chat-card",
    ".awww-ticker",
    ".awww-feature",
    ".awww-services",
    ".awww-insight",
    ".panel",
    ".tool-card",
    ".campus-panel",
    ".knowledge-card",
    ".result-panel",
    ".task-card",
    ".search-bar",
    ".login-card"
  ].join(","));

  targets.forEach((node, index) => {
    if (node.dataset.motionReady === "true") return;
    node.dataset.motionReady = "true";
    const rect = node.getBoundingClientRect();
    const isInitialViewport = rect.top < window.innerHeight * 1.05 && rect.bottom > -30;
    node.classList.add("reveal-item");
    node.style.setProperty("--reveal-delay", isInitialViewport ? "0ms" : `${Math.min(index * 42, 420)}ms`);
    if (isInitialViewport) {
      node.classList.add("is-visible", "is-immediate");
    } else {
      node.classList.add("is-pending");
    }
  });

  if (reduceMotion) {
    targets.forEach(node => node.classList.add("is-visible"));
    return;
  }

  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-visible");
        entry.target.classList.remove("is-pending");
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.12, rootMargin: "0px 0px -8% 0px" });

  targets.forEach(node => {
    if (node.classList.contains("is-pending")) observer.observe(node);
  });
}

function bindTilt() {
  if (reduceMotion || window.innerWidth < 900) return;
  document.querySelectorAll(".exhibit-card, .awww-feature, .tool-card, .campus-panel").forEach(card => {
    if (card.dataset.tiltReady === "true") return;
    card.dataset.tiltReady = "true";
    card.addEventListener("pointermove", event => {
      const rect = card.getBoundingClientRect();
      const x = (event.clientX - rect.left) / rect.width - 0.5;
      const y = (event.clientY - rect.top) / rect.height - 0.5;
      card.style.setProperty("--tilt-x", `${(-y * 5).toFixed(2)}deg`);
      card.style.setProperty("--tilt-y", `${(x * 6).toFixed(2)}deg`);
      card.style.setProperty("--shine-x", `${((x + 0.5) * 100).toFixed(1)}%`);
      card.style.setProperty("--shine-y", `${((y + 0.5) * 100).toFixed(1)}%`);
      card.classList.add("is-tilting");
    });
    card.addEventListener("pointerleave", () => {
      card.classList.remove("is-tilting");
      card.style.removeProperty("--tilt-x");
      card.style.removeProperty("--tilt-y");
    });
  });
}

function bindParallax() {
  if (reduceMotion) return;
  const hero = document.querySelector(".page-art-hero, .awww-title");
  if (!hero) return;
  let ticking = false;
  window.addEventListener("scroll", () => {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(() => {
      const offset = Math.min(window.scrollY * 0.08, 42);
      document.documentElement.style.setProperty("--scroll-drift", `${offset}px`);
      ticking = false;
    });
  }, { passive: true });
}

prepareReveal();
bindTilt();
bindParallax();
