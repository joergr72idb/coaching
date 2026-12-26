// Coaching course: notes autosave, answers on demand, small comforts. No libraries.
(function () {
  "use strict";
  const $ = (s, el) => (el || document).querySelector(s);
  const LANG = document.documentElement.lang === "de" ? "de" : "en";
  const TX = {
    en: {
      copy: "copy", copied: "copied", saving: "saving…", saved: "saved", loaded: "loaded from file",
      notSaved: "not saved: ", offline: "not saved - is serve.py still running?",
      changed: (f) => f + " was changed outside this page (in an editor?).\n\n" +
        "OK = load the file's version (your typing here is lost)\nCancel = keep what's here and overwrite the file",
      show: "Show the answers", hide: "Hide the answers", answers: "Answers", trainerView: " (trainer view)",
      loggedOut: "not saved - you are logged out. Copy your text, log in again.",
      na: "Not available.", lockedHint: "Answers open once your notes for this lesson have something in them.",
    },
    de: {
      copy: "kopieren", copied: "kopiert", saving: "speichere…", saved: "gespeichert", loaded: "aus der Datei geladen",
      notSaved: "nicht gespeichert: ", offline: "nicht gespeichert - läuft serve.py noch?",
      changed: (f) => f + " wurde außerhalb dieser Seite geändert (in einem Editor?).\n\n" +
        "OK = die Fassung aus der Datei laden (Ihre Eingabe hier geht verloren)\n" +
        "Abbrechen = das hier Geschriebene behalten und die Datei überschreiben",
      show: "Lösungen zeigen", hide: "Lösungen verbergen", answers: "Lösungen", trainerView: " (Trainer-Ansicht)",
      loggedOut: "nicht gespeichert - Sie sind abgemeldet. Text kopieren, neu anmelden.",
      na: "Nicht verfügbar.", lockedHint: "Die Lösungen öffnen sich, sobald Ihre Notizen zu dieser Lektion etwas enthalten.",
    },
  }[LANG];

  // dark mode button: switches to the other look and remembers it in a cookie for a year
  const themeButton = document.querySelector("button.theme");
  if (themeButton) themeButton.addEventListener("click", () => {
    const root = document.documentElement;
    const dark = root.dataset.theme ? root.dataset.theme === "dark"
      : window.matchMedia("(prefers-color-scheme: dark)").matches;
    const next = dark ? "light" : "dark";
    root.dataset.theme = next;
    document.cookie = "theme=" + next + "; path=/; max-age=31536000; SameSite=Lax";
  });

  // language flags: English is the default; switching to German shows a recommendation first
  const setLang = (l) => {
    document.cookie = "lang=" + l + "; path=/; max-age=31536000; SameSite=Lax";
    location.reload();
  };
  document.querySelectorAll("button.flag").forEach((b) => {
    b.addEventListener("click", () => {
      const l = b.dataset.lang;
      if (l === LANG) return;
      if (l === "de") {
        showMessage("Sie haben gerade auf Deutsch umgeschaltet. Es wird empfohlen, die Übungen auf Englisch durchzuführen.",
          "OK", () => setLang("de"));
      } else setLang(l);
    });
  });

  function showMessage(text, okLabel, onOk) {
    const back = document.createElement("div");
    back.className = "modalback";
    back.innerHTML = '<div class="modal" role="alertdialog" aria-modal="true" aria-labelledby="modaltext">' +
      '<p id="modaltext"></p><div class="modalbuttons"><button class="button">' + okLabel + "</button></div></div>";
    back.querySelector("#modaltext").textContent = text;
    const ok = back.querySelector("button");
    const close = () => { back.remove(); document.removeEventListener("keydown", key); onOk(); };
    const key = (e) => { if (e.key === "Escape" || e.key === "Enter") { e.preventDefault(); close(); } };
    ok.addEventListener("click", close);
    document.addEventListener("keydown", key);
    document.body.appendChild(back);
    ok.focus();
  }

  // menu on small screens
  const tog = $("#navtoggle");
  if (tog) tog.addEventListener("click", () => document.body.classList.toggle("navopen"));

  // copy buttons on code blocks
  document.querySelectorAll("article pre").forEach((pre) => {
    const b = document.createElement("button");
    b.className = "copy";
    b.textContent = TX.copy;
    b.addEventListener("click", () => {
      const t = pre.querySelector("code").innerText;
      const ok = () => { b.textContent = TX.copied; setTimeout(() => (b.textContent = TX.copy), 1200); };
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(ok, () => {});
      else { const r = document.createRange(); r.selectNodeContents(pre); getSelection().removeAllRanges(); getSelection().addRange(r); }
    });
    pre.appendChild(b);
  });

  // forms that need a yes first (deleting an account)
  document.querySelectorAll("form[data-confirm]").forEach((f) => {
    f.addEventListener("submit", (e) => { if (!confirm(f.dataset.confirm)) e.preventDefault(); });
  });

  // start buttons for the emulators (S1-S6, B10): the server knows what each key starts
  const boxes = document.querySelectorAll(".launch");
  if (boxes.length) {
    const post = (url) => fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" })
      .then((r) => r.json().catch(() => ({})));
    const show = (running) => {
      boxes.forEach((b) => {
        const on = !!running[b.dataset.key];
        b.querySelector(".stopbtn").hidden = !on;
        const go = b.querySelector(".launchbtn");
        if (!go.dataset.off) go.disabled = on;
        if (on) b.querySelector(".launchstate").textContent = b.dataset.running;
        else if (b.dataset.wasOn) b.querySelector(".launchstate").textContent = "";
        b.dataset.wasOn = on ? "1" : "";
      });
    };
    const poll = () => fetch("/api/launch").then((r) => r.json()).then((j) => show(j.running || {})).catch(() => {});
    boxes.forEach((b) => {
      const go = b.querySelector(".launchbtn");
      if (go.disabled) go.dataset.off = "1";               // not set up: stays off
      go.addEventListener("click", () => {
        go.disabled = true;
        post("/api/launch/" + b.dataset.key).then((j) => {
          b.querySelector(".launchstate").textContent = j.message || "";
          if (j.state !== "started" && j.state !== "running") go.disabled = false;
          setTimeout(poll, 1500);
        });
      });
      b.querySelector(".stopbtn").addEventListener("click", () => post("/api/stop/" + b.dataset.key).then(poll));
    });
    poll();
    setInterval(poll, 3000);
  }

  const aside = $("aside.notes");
  if (!aside) return;

  const lesson = aside.dataset.lesson;
  const ta = $("#notes");
  const saved = $("#saved");
  const ansBtn = $("#showanswers");
  const ansBox = $("#answers");
  const trainer = aside.dataset.trainer === "1";
  let mtime = parseFloat(aside.dataset.mtime);
  let timer = null, dirty = false, saving = false;

  const setState = (txt, cls) => { saved.textContent = txt; saved.className = "saved " + (cls || ""); };
  const setDot = (st) => {
    const a = document.querySelector('nav a[href="/lesson/' + lesson + '"] .dot');
    if (a) a.className = "dot " + st;
  };

  async function post(url, body) {
    const r = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    let j = {};
    try { j = await r.json(); } catch (e) { /* empty */ }
    return { status: r.status, body: j };
  }

  async function save(force) {
    if (saving) { schedule(); return; }
    saving = true; dirty = false;
    setState(TX.saving);
    try {
      const r = await post("/api/notes/" + lesson, { text: ta.value, mtime: mtime, force: !!force });
      if (r.status === 200) {
        mtime = r.body.mtime;
        setState(TX.saved, "ok");
        setDot(r.body.status);
      } else if (r.status === 409) {
        dirty = true;
        const load = confirm(TX.changed("notes/" + lesson + ".md"));
        if (load) { ta.value = r.body.text; mtime = r.body.mtime; dirty = false; setState(TX.loaded, "ok"); }
        else { saving = false; return save(true); }
      } else {
        dirty = true;
        setState(r.status === 401 ? TX.loggedOut : TX.notSaved + (r.body.error || r.status), "err");
      }
    } catch (e) {
      dirty = true;
      setState(TX.offline, "err");
    }
    saving = false;
  }

  function schedule() {
    clearTimeout(timer);
    timer = setTimeout(save, 700);
  }

  ta.addEventListener("input", () => { dirty = true; setState("…"); schedule(); });
  ta.addEventListener("keydown", (e) => {
    if (e.key === "Tab" && !e.shiftKey) {
      e.preventDefault();
      const s = ta.selectionStart;
      ta.setRangeText("  ", s, ta.selectionEnd, "end");
      ta.dispatchEvent(new Event("input"));
    }
  });
  document.addEventListener("keydown", (e) => {
    if ((e.ctrlKey || e.metaKey) && e.key === "s") { e.preventDefault(); clearTimeout(timer); save(); }
  });
  window.addEventListener("beforeunload", (e) => { if (dirty) { e.preventDefault(); e.returnValue = ""; } });

  $("#notesmax").addEventListener("click", () => document.body.classList.toggle("wide-notes"));

  $("#done").addEventListener("change", async (e) => {
    const r = await post("/api/done/" + lesson, { done: e.target.checked });
    if (r.status === 200) setDot(r.body.status);
  });

  if (ansBtn) {
    ansBtn.addEventListener("click", async () => {
      if (ansBox.classList.contains("open")) {
        ansBox.classList.remove("open"); ansBox.innerHTML = ""; ansBtn.textContent = TX.show; return;
      }
      if (dirty) { clearTimeout(timer); await save(); }
      const r = await fetch("/api/answers/" + lesson);
      const j = await r.json();
      ansBox.classList.add("open");
      if (r.ok) {
        ansBox.innerHTML = '<div class="label">' + TX.answers + (trainer ? TX.trainerView : "") + "</div>" + j.html;
        ansBtn.textContent = TX.hide;
      } else {
        const msg = document.createElement("p");
        msg.className = "locked";
        msg.textContent = j.error || TX.na;
        const small = document.createElement("small");
        small.textContent = TX.lockedHint;
        msg.append(document.createElement("br"), small);
        ansBox.replaceChildren(msg);
      }
    });
  }

  // jump to #trainer etc. after layout
  if (location.hash) { const t = document.getElementById(location.hash.slice(1)); if (t) t.scrollIntoView(); }
})();
