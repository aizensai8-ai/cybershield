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

  // Forms that ask "are you sure?" first (no inline JavaScript, so the strict security policy can block injected scripts)
  document.querySelectorAll("form[data-confirm]").forEach((f) => {
    f.addEventListener("submit", (e) => { if (!confirm(f.dataset.confirm)) e.preventDefault(); });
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

  // Ask CyberShield: send the question, show the checked answer as chat bubbles.
  const askForm = document.getElementById("ask-form");
  const log = document.getElementById("chat-log");
  if (askForm && log) {
    const input = document.getElementById("q");
    const shield = log.querySelector(".msg-av").outerHTML;
    const el = (tag, cls, text) => {
      const e = document.createElement(tag);
      if (cls) e.className = cls;
      if (text !== undefined) e.textContent = text;
      return e;
    };
    const chips = (list) => {
      const box = el("div", "examples related");
      list.forEach((q) => { const c = el("button", "chip", q); c.type = "button"; c.dataset.ask = q; box.append(c); });
      return box;
    };
    const botMsg = () => {
      const m = el("div", "msg bot");
      m.insertAdjacentHTML("afterbegin", shield);
      const body = el("div", "msg-body");
      m.append(body);
      log.append(m);
      return body;
    };
    const send = async (q) => {
      q = q.trim();
      if (!q) return;
      const u = el("div", "msg user");
      u.append(el("div", "msg-body", q));
      log.append(u);
      const body = botMsg();
      body.append(el("p", "typing", "Looking for a checked answer..."));
      if (window.shieldy) window.shieldy.react("think", "Hmm, let me look that up...");
      log.scrollTop = log.scrollHeight;
      let r;
      try {
        const res = await fetch("/api/ask", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ q }) });
        r = await res.json();
      } catch (e) {
        r = { ok: false, error: "Something went wrong. Is the CyberShield app still running?" };
      }
      body.textContent = "";
      if (!r.ok) {
        body.append(el("p", "", r.error));
      } else if (r.found) {
        body.append(el("p", "msg-title", r.title));
        const say = el("div", "say");
        say.append(el("span", "say-lbl", "Say it like this"), document.createTextNode(r.say));
        body.append(say);
        const ans = el("div", "answer");
        ans.innerHTML = r.answer_html; // already escaped by the server (assistant.to_html)
        body.append(ans);
        r.code.forEach((c) => {
          const blk = el("div", "code-blk");
          blk.append(el("div", "code-file", `${c.file} · line ${c.line}`), el("pre", "", c.text));
          body.append(blk);
        });
        if (r.page_url) {
          const p = el("p", "small");
          const a = el("a", "", `See it on the ${r.page.charAt(0).toUpperCase() + r.page.slice(1)} page →`);
          a.href = r.page_url;
          p.append(a);
          body.append(p);
        }
      } else {
        const p = el("p");
        p.append("I don't have a checked answer for that yet. I only answer questions about ", el("b", "", "CyberShield"), ", so I won't guess.");
        body.append(p, el("p", "small muted", "Maybe you meant one of these:"));
      }
      if (r.ok && r.related && r.related.length) body.append(chips(r.related));
      log.scrollTop = log.scrollHeight;
      if (window.shieldy) {
        if (r.ok && r.found) window.shieldy.react("happy", "Found it! That answer is checked against our files.");
        else window.shieldy.react("unsure", "I don't know that one, so I won't guess. Try another question!");
      }
    };
    askForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const q = input.value;
      input.value = "";
      send(q);
      input.focus();
    });
    log.addEventListener("click", (e) => {
      const chip = e.target.closest("[data-ask]");
      if (chip) send(chip.dataset.ask);
    });
  }

  // Shieldy the mascot: each click does a random trick and says a safety tip
  const buddy = document.querySelector(".mascot-wrap");
  if (buddy) {
    const bubble = buddy.querySelector(".bubble");
    const tricks = ["do-jump", "do-spin", "do-wave", "do-dance", "do-scan"];
    const tips = [
      "Banks never ask for your OTP. Not by call, SMS or email!",
      "Read the name right before the first single '/'. That's the real owner.",
      "A padlock means encrypted, not genuine. Scam sites have them too.",
      "You never need your UPI PIN to RECEIVE money.",
      "Only install apps from Play Store. Never .apk files from links!",
      "'Account blocked! Act now!' Hurry is a scammer's favourite trick.",
      "Lost money to fraud? Call 1930 or visit cybercrime.gov.in at once.",
      "Turn on two-factor login for email, Instagram and banking.",
      "Paste any link in the box and I'll check it for you!",
    ];
    let lastTrick = "", lastTip = -1, timer = 0, trickTimer = 0;
    const heartSvg = '<svg viewBox="0 0 7 6" shape-rendering="crispEdges" fill="#FF6B8B">' +
      '<rect x="1" y="0" width="2" height="1"/><rect x="4" y="0" width="2" height="1"/><rect x="0" y="1" width="7" height="2"/>' +
      '<rect x="1" y="3" width="5" height="1"/><rect x="2" y="4" width="3" height="1"/><rect x="3" y="5" width="1" height="1"/></svg>';

    const hearts = (n) => {
      for (let i = 0; i < n; i++) {
        const h = document.createElement("span");
        h.className = "s-heart";
        h.innerHTML = heartSvg;
        h.style.setProperty("--dx", `${(i - (n - 1) / 2) * 18}px`);
        h.style.animationDelay = `${i * 120}ms`;
        buddy.appendChild(h);
        setTimeout(() => h.remove(), 1500 + i * 120);
      }
    };

    buddy.addEventListener("click", () => {
      let trick;
      do { trick = tricks[Math.floor(Math.random() * tricks.length)]; } while (trick === lastTrick);
      let tip;
      do { tip = Math.floor(Math.random() * tips.length); } while (tip === lastTip);
      lastTrick = trick; lastTip = tip;

      buddy.classList.remove(...tricks, "do-wiggle", "happy", "talk");
      void buddy.offsetWidth;                       // restart the animation if clicked again quickly
      buddy.classList.add(trick, "happy", "talk");
      bubble.textContent = tips[tip];
      hearts(trick === "do-dance" || trick === "do-jump" ? 3 : 1);

      clearTimeout(trickTimer); clearTimeout(timer);
      trickTimer = setTimeout(() => buddy.classList.remove(trick, "happy"), 1000);
      timer = setTimeout(() => buddy.classList.remove("talk"), 4000);
      lastClick = Date.now();
    });

    // Other parts of the page (the Ask chat) can make Shieldy react
    window.shieldy = {
      react(kind, text) {
        buddy.classList.remove(...tricks, "do-wiggle", "happy", "thinking", "mood-warn");
        void buddy.offsetWidth;
        bubble.textContent = text;
        buddy.classList.add("talk");
        clearTimeout(trickTimer); clearTimeout(timer);
        lastClick = Date.now();
        if (kind === "think") { buddy.classList.add("thinking"); return; }
        if (kind === "happy") { buddy.classList.add("happy", "do-jump"); hearts(1); }
        if (kind === "unsure") buddy.classList.add("mood-warn", "do-wiggle");
        trickTimer = setTimeout(() => buddy.classList.remove("do-jump", "do-wiggle", "happy", "mood-warn"), 2200);
        timer = setTimeout(() => buddy.classList.remove("talk"), 4000);
      },
    };

    // On the result page Shieldy says what it thinks of the link straight away
    if (buddy.dataset.say) {
      buddy.classList.add("talk");
      timer = setTimeout(() => buddy.classList.remove("talk"), 5000);
    }

    // Now and then Shieldy does a small trick by itself, so it feels alive
    let lastClick = 0;
    const calm = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const idle = () => {
      const busy = buddy.matches(":hover") || buddy.className.includes("do-") || Date.now() - lastClick < 6000;
      if (!calm && !document.hidden && !busy) {
        const t = ["do-wave", "do-wiggle", "do-scan"][Math.floor(Math.random() * 3)];
        buddy.classList.add(t);
        setTimeout(() => buddy.classList.remove(t), 1000);
      }
      setTimeout(idle, 9000 + Math.random() * 7000);
    };
    setTimeout(idle, 5000);
  }
});
