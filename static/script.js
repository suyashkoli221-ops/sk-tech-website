const $ = id => document.getElementById(id);

// Light / dark theme, remembered between pages
if (localStorage.getItem("theme") === "light") document.body.classList.add("light");
$("theme").addEventListener("click", () => {
  const light = document.body.classList.toggle("light");
  localStorage.setItem("theme", light ? "light" : "dark");
});

// Show / hide password (only on sign-in and sign-up pages)
$("show")?.addEventListener("click", () => {
  const hidden = $("password").type === "password";
  $("password").type = hidden ? "text" : "password";
  $("show").textContent = hidden ? "Hide" : "Show";
});

// Scroll animations: reveal items when they come into view
if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver(entries => {
    entries.filter(e => e.isIntersecting).forEach((e, i) => {
      setTimeout(() => e.target.classList.add("visible"), i * 150);
      observer.unobserve(e.target);
    });
  }, { threshold: 0.15 });

  document.querySelectorAll(".card, .contact-form").forEach(el => {
    el.classList.add("reveal");
    observer.observe(el);
  });
}
