// CyberShield - small helpers. No tracking, no external scripts.
document.addEventListener("DOMContentLoaded", () => {
  // Tabs on the home page: "One link" / "Many links"
  document.querySelectorAll("[data-tab]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-tab]").forEach((b) => b.classList.toggle("active", b === btn));
      document.querySelectorAll("[data-panel]").forEach((p) => {
        p.hidden = p.dataset.panel !== btn.dataset.tab;
      });
    });
  });

  // Example chips fill the input box
  document.querySelectorAll("[data-example]").forEach((chip) => {
    chip.addEventListener("click", () => {
      const input = document.getElementById("url");
      if (input) { input.value = chip.dataset.example; input.focus(); }
    });
  });

  // Animate the risk gauge
  document.querySelectorAll(".gauge .bar").forEach((bar) => {
    const risk = Number(bar.dataset.risk || 0);
    const len = 2 * Math.PI * 52;
    bar.style.strokeDasharray = len;
    bar.style.strokeDashoffset = len;
    // setTimeout (not requestAnimationFrame) so the arc is drawn even if the tab opens in the background
    setTimeout(() => { bar.style.strokeDashoffset = len * (1 - risk / 100); }, 80);
  });

  // Quiz progress bar
  const quiz = document.getElementById("quiz");
  if (quiz) {
    const total = Number(quiz.dataset.total);
    const fill = document.querySelector(".progress .fill");
    const label = document.getElementById("answered");
    const update = () => {
      const done = new Set([...quiz.querySelectorAll("input[type=radio]:checked")].map((i) => i.name)).size;
      fill.style.width = (100 * done / total) + "%";
      label.textContent = done;
    };
    quiz.addEventListener("change", update);
    quiz.addEventListener("submit", (e) => {
      const done = new Set([...quiz.querySelectorAll("input[type=radio]:checked")].map((i) => i.name)).size;
      if (done < total && !confirm(`You answered ${done} of ${total}. Submit anyway?`)) e.preventDefault();
    });
  }
});
