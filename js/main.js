/* Networking Austin — site behavior (no dependencies) */
(function () {
  "use strict";
  var CFG = window.NA_CONFIG || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ---------- Mobile nav ---------- */
  var toggle = $(".nav-toggle"), links = $(".nav-links");
  if (toggle && links) {
    toggle.addEventListener("click", function () {
      var open = links.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open);
    });
    links.addEventListener("click", function (e) {
      if (e.target.tagName === "A") { links.classList.remove("open"); toggle.setAttribute("aria-expanded", "false"); }
    });
  }
  $$("[data-year]").forEach(function (el) { el.textContent = new Date().getFullYear(); });

  /* ---------- Dates ---------- */
  var MONTHS = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];
  var DAYS = ["Sunday","Monday","Tuesday","Wednesday","Thursday","Friday","Saturday"];
  function parseISO(d) { var p = d.split("-"); return new Date(+p[0], +p[1] - 1, +p[2]); }
  function iso(d) { return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); }
  function longDate(d) { return DAYS[d.getDay()] + ", " + MONTHS[d.getMonth()] + " " + d.getDate(); }
  // Upcoming Thursdays; today counts until the meeting ends (8:30am).
  function thursdays(n) {
    var now = new Date(), d = new Date(now.getFullYear(), now.getMonth(), now.getDate());
    var past = now.getDay() === 4 && (now.getHours() > 8 || (now.getHours() === 8 && now.getMinutes() >= 30));
    if (past) d.setDate(d.getDate() + 1);
    while (d.getDay() !== 4) d.setDate(d.getDate() + 1);
    var out = [];
    for (var i = 0; i < n; i++) { out.push(new Date(d)); d.setDate(d.getDate() + 7); }
    return out;
  }
  function eventFor(dateIso) {
    var evs = window.NA_EVENTS || [];
    for (var i = 0; i < evs.length; i++) if (evs[i].date === dateIso) return evs[i];
    return null;
  }
  function nextBreakfast() {
    var t = thursdays(1)[0], ev = eventFor(iso(t));
    return { date: t, event: ev, url: ev ? ev.url : CFG.eventbriteOrganizer };
  }

  /* ---------- Next breakfast card ---------- */
  $$("[data-next-breakfast]").forEach(function (box) {
    var nb = nextBreakfast(), d = nb.date, ev = nb.event;
    $(".m", box).textContent = MONTHS[d.getMonth()];
    $(".d", box).textContent = d.getDate();
    $(".w", box).textContent = "Thu";
    $("[data-nb-title]", box).textContent = "Next breakfast: " + longDate(d);
    var pill = $(".pill", box), btn = $("a.btn", box);
    if (ev && !ev.soldOut) { pill.textContent = "Seats available"; pill.classList.add("ok"); btn.textContent = "Reserve your seat"; }
    else if (ev && ev.soldOut) { pill.textContent = "Sold out"; btn.textContent = "See next dates"; btn.href = CFG.eventbriteOrganizer; return; }
    else { pill.textContent = "Every Thursday"; btn.textContent = "Reserve on Eventbrite"; }
    btn.href = nb.url;
  });

  /* ---------- Thursday picker (guest form) ---------- */
  $$("select[data-thursdays]").forEach(function (sel) {
    thursdays(8).forEach(function (d, i) {
      var o = document.createElement("option");
      o.value = longDate(d); o.textContent = longDate(d) + (i === 0 ? " (this week)" : "");
      o.setAttribute("data-iso", iso(d));
      sel.appendChild(o);
    });
    sel.appendChild(new Option("Not sure yet", "Not sure yet"));
  });

  /* ---------- Validation ---------- */
  function validate(scope) {
    var ok = true, first = null;
    $$("input,select,textarea", scope).forEach(function (f) {
      if (f.closest(".hp") || f.type === "hidden") return;
      var err = f.closest(".field") && $(".err", f.closest(".field"));
      var valid = f.checkValidity();
      f.setAttribute("aria-invalid", valid ? "false" : "true");
      if (err) err.textContent = valid ? "" : (f.type === "checkbox" ? "Please check this box to continue." : f.validity.valueMissing ? "Required." : f.type === "email" ? "Enter a valid email." : f.validity.patternMismatch ? (f.title || "Check this field.") : "Check this field.");
      if (!valid) { ok = false; first = first || f; }
    });
    if (first) first.focus();
    return ok;
  }
  $$("form[data-na-form] input, form[data-na-form] textarea, form[data-na-form] select").forEach(function (f) {
    f.addEventListener("input", function () { if (f.getAttribute("aria-invalid") === "true" && f.checkValidity()) { f.setAttribute("aria-invalid", "false"); var e = f.closest(".field") && $(".err", f.closest(".field")); if (e) e.textContent = ""; } });
  });

  /* ---------- Submit via FormSubmit (no backend) ---------- */
  function send(form, extra) {
    var data = {};
    $$("input,select,textarea", form).forEach(function (f) {
      if (!f.name || f.closest(".hp")) return;
      if (f.type === "checkbox") data[f.name] = f.checked ? "Yes" : "No";
      else data[f.name] = f.value.trim();
    });
    var hp = $(".hp input", form);
    if (hp && hp.value) return Promise.resolve({ success: "true" }); // bot
    Object.keys(extra || {}).forEach(function (k) { data[k] = extra[k]; });
    data._template = "table";
    data._captcha = "false";
    return fetch("https://formsubmit.co/ajax/" + CFG.formEmail, {
      method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify(data)
    }).then(function (r) { return r.json(); });
  }
  function status(form, kind, msg) {
    var s = $(".form-status", form); if (!s) return;
    s.className = "form-status show " + kind; s.textContent = msg;
  }
  function busy(btn, on, label) {
    if (!btn) return;
    if (on) { btn.dataset.label = btn.textContent; btn.textContent = label || "Sending…"; btn.disabled = true; }
    else { btn.textContent = btn.dataset.label; btn.disabled = false; }
  }
  var FAIL = "Something went wrong sending that. Please try again, or call 512-589-1229.";

  /* Simple forms: contact + start-a-group */
  $$("form[data-na-form=simple]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!validate(form)) return;
      var btn = $("button[type=submit]", form); busy(btn, true);
      send(form, { _subject: form.dataset.subject || "Website message" }).then(function (r) {
        if (String(r.success) !== "true") throw r;
        form.reset(); busy(btn, false);
        var done = form.dataset.done && document.getElementById(form.dataset.done);
        if (done) { form.hidden = true; done.hidden = false; done.focus(); }
        else status(form, "ok", "Thanks — your message is on its way. We'll be in touch soon.");
      }).catch(function () { busy(btn, false); status(form, "bad", FAIL); });
    });
  });

  /* Guest form → then reserve on Eventbrite */
  var guest = $("form[data-na-form=guest]");
  if (guest) {
    guest.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!validate(guest)) return;
      var btn = $("button[type=submit]", guest); busy(btn, true);
      var sel = $("select[name=Visit_date]", guest), opt = sel.options[sel.selectedIndex];
      var dIso = opt && opt.getAttribute("data-iso"), ev = dIso && eventFor(dIso);
      var firstName = ($("[name=Name]", guest).value || "").split(" ")[0];
      send(guest, { _subject: "New guest: " + $("[name=Name]", guest).value + " — " + sel.value }).then(function (r) {
        if (String(r.success) !== "true") throw r;
        var done = $("#guest-done");
        $("[data-guest-name]", done).textContent = firstName || "there";
        $("[data-guest-date]", done).textContent = dIso ? longDate(parseISO(dIso)) : "your Thursday";
        var link = $("[data-guest-eb]", done);
        link.href = ev && !ev.soldOut ? ev.url : CFG.eventbriteOrganizer;
        $("[data-guest-eb-note]", done).textContent = ev && !ev.soldOut
          ? "Your Thursday is open on Eventbrite. Grab your breakfast ticket to hold your seat."
          : "Tickets for each Thursday are posted on Eventbrite. If your date isn't listed yet, check back closer to the day.";
        guest.hidden = true; done.hidden = false; done.focus();
        window.scrollTo({ top: done.getBoundingClientRect().top + window.scrollY - 100 });
      }).catch(function () { busy(btn, false); status(guest, "bad", FAIL); });
    });
  }

  /* Membership application: multi-step → Stripe */
  var app = $("form[data-na-form=apply]");
  if (app) {
    var steps = $$(".step", app), dots = $$(".steps li", app), cur = 0;
    var appId = "NA-" + Date.now().toString(36).toUpperCase();
    $("[name=Application_ID]", app).value = appId;
    $("[name=Date_signed]", app).value = new Date().toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });
    function show(i) {
      cur = i;
      steps.forEach(function (s, k) { s.classList.toggle("on", k === i); });
      dots.forEach(function (d, k) { d.classList.toggle("on", k === i); d.classList.toggle("done", k < i); });
      if (i === steps.length - 1) buildReview();
      var top = app.getBoundingClientRect().top + window.scrollY - 100;
      if (window.scrollY > top) window.scrollTo({ top: top });
      var h = $("h2,h3", steps[i]); if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
    }
    function buildReview() {
      var dl = $("#review"), html = "";
      $$("[data-review]", app).forEach(function (f) {
        if (!f.value.trim()) return;
        html += "<dt>" + f.dataset.review + "</dt><dd></dd>";
      });
      dl.innerHTML = html;
      var dds = $$("dd", dl), i = 0;
      $$("[data-review]", app).forEach(function (f) { if (f.value.trim()) dds[i++].textContent = f.value.trim(); });
    }
    $$("[data-next]", app).forEach(function (b) { b.addEventListener("click", function () { if (validate(steps[cur])) show(cur + 1); }); });
    $$("[data-back]", app).forEach(function (b) { b.addEventListener("click", function () { show(cur - 1); }); });
    $$("[data-goto]", app).forEach(function (b) { b.addEventListener("click", function () { show(+b.dataset.goto); }); });
    $$("[data-print]").forEach(function (b) { b.addEventListener("click", function () { window.print(); }); });
    var payBtn = $("[data-pay-label]", app);
    if (payBtn && !CFG.stripeMembershipLink) payBtn.textContent = "Submit application";
    app.addEventListener("submit", function (e) {
      e.preventDefault();
      for (var k = 0; k < steps.length; k++) { if (!validate(steps[k])) { show(k); validate(steps[k]); return; } }
      var btn = $("button[type=submit]", app); busy(btn, true, "Submitting…");
      var name = $("[name=First_name]", app).value + " " + $("[name=Last_name]", app).value;
      send(app, { _subject: "Membership application: " + name + " (" + appId + ")" }).then(function (r) {
        if (String(r.success) !== "true") throw r;
        if (CFG.stripeMembershipLink) {
          status(app, "ok", "Application received. Taking you to secure checkout…");
          var sep = CFG.stripeMembershipLink.indexOf("?") > -1 ? "&" : "?";
          window.location.href = CFG.stripeMembershipLink + sep + "client_reference_id=" + encodeURIComponent(appId);
        } else {
          var done = $("#apply-done"); $("[data-app-id]", done).textContent = appId;
          app.hidden = true; done.hidden = false; done.focus();
        }
      }).catch(function () { busy(btn, false); status(app, "bad", FAIL); });
    });
  }
})();
