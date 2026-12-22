(() => {
  const root = document.documentElement, key = "phishguard-theme";
  const read = () => { try { return localStorage.getItem(key); } catch { return null; } };
  root.dataset.theme = read() === "dark" ? "dark" : "light";
  document.addEventListener("DOMContentLoaded", () => {
    const btn = document.getElementById("themeToggle");
    const label = () => {
      const dark = root.dataset.theme === "dark";
      document.getElementById("themeIcon").textContent = dark ? "☀" : "☾";
      btn.setAttribute("aria-label", dark ? "Switch to light mode" : "Switch to dark mode");
    };
    btn.addEventListener("click", () => {
      root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
      try { localStorage.setItem(key, root.dataset.theme); } catch {}
      label();
    });
    label();
    document.getElementById("navToggle").addEventListener("click", () => root.classList.toggle("nav-alt"));
  });
})();
