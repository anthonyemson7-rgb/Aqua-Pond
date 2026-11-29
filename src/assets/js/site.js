/* Aqua Pond site script: navigation, cookie consent + analytics, quote forms.
   Replaces the WordPress/Bricks scripts. No dependencies. */
(function () {
  "use strict";
  var CFG = window.AP_CONFIG || {};
  var CONSENT_KEY = "ap_cookie_consent";
  var desktop = window.matchMedia("(min-width: 1024px)");

  function store(key, val) {
    try { if (val === undefined) return localStorage.getItem(key); localStorage.setItem(key, val); }
    catch (e) { return null; }
  }

  /* ---------------------------------------------------------------- navigation */
  function initNav() {
    document.querySelectorAll(".brxe-nav-menu").forEach(function (nav) {
      var toggle = nav.querySelector(".bricks-mobile-menu-toggle");
      var overlay = nav.querySelector(".bricks-mobile-menu-overlay");
      function setOpen(open) {
        nav.classList.toggle("show-mobile-menu", open);
        document.body.classList.toggle("no-scroll", open);
        if (toggle) {
          toggle.setAttribute("aria-expanded", open ? "true" : "false");
          toggle.setAttribute("aria-label", open ? "Close mobile menu" : "Open mobile menu");
        }
      }
      if (toggle) toggle.addEventListener("click", function () { setOpen(!nav.classList.contains("show-mobile-menu")); });
      if (overlay) overlay.addEventListener("click", function () { setOpen(false); });
      document.addEventListener("keydown", function (e) { if (e.key === "Escape") setOpen(false); });
      desktop.addEventListener && desktop.addEventListener("change", function () { setOpen(false); });
    });

    document.querySelectorAll(".menu-item-has-children").forEach(function (li) {
      var btn = li.querySelector(":scope > .brx-submenu-toggle button");
      function set(open) {
        li.classList.toggle("open", open);
        if (btn) btn.setAttribute("aria-expanded", open ? "true" : "false");
      }
      if (btn) btn.addEventListener("click", function (e) {
        e.preventDefault();
        set(!li.classList.contains("open"));
      });
      if (li.closest(".bricks-nav-menu")) {
        li.addEventListener("mouseenter", function () { if (desktop.matches) set(true); });
        li.addEventListener("mouseleave", function () { if (desktop.matches) set(false); });
        li.addEventListener("focusout", function (e) { if (!li.contains(e.relatedTarget)) set(false); });
      }
    });
  }

  /* ---------------------------------------------------------------- cookies + analytics */
  function loadAnalytics() {
    if (!CFG.ga || window.__apGa) return;
    window.__apGa = true;
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(CFG.ga);
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    window.gtag("config", CFG.ga, { anonymize_ip: true });
  }

  function initCookies() {
    var popup = document.querySelector(".brx-popup");
    function show() { if (popup) popup.classList.remove("hide"); }
    function hide() { if (popup) popup.classList.add("hide"); }
    function choose(value) {
      store(CONSENT_KEY, value);
      hide();
      if (value === "all") loadAnalytics();
      else if (window.__apGa) {
        // analytics already ran this visit; clear its cookies and reload without it
        document.cookie.split(";").forEach(function (c) {
          var name = c.split("=")[0].trim();
          if (/^_ga/.test(name)) {
            document.cookie = name + "=; Max-Age=0; path=/; domain=." + location.hostname.replace(/^www\./, "");
            document.cookie = name + "=; Max-Age=0; path=/";
          }
        });
        location.reload();
      }
    }
    document.addEventListener("click", function (e) {
      var a = e.target.closest && e.target.closest('a[href="#accept-cookies"], a[href="#reject-cookies"], a[href="#cookie-settings"]');
      if (!a) return;
      e.preventDefault();
      var h = a.getAttribute("href");
      if (h === "#accept-cookies") choose("all");
      else if (h === "#reject-cookies") choose("essential");
      else show();
    });
    var consent = store(CONSENT_KEY);
    if (consent === "all") loadAnalytics();
    else if (!consent) show();
  }

  /* ---------------------------------------------------------------- forms */
  function initForms() {
    document.querySelectorAll("form.ap-form").forEach(function (form) {
      var status = form.querySelector(".ap-form-status");
      var file = form.querySelector('input[type="file"]');
      var button = form.querySelector('button[type="submit"]');

      function say(msg, isError) {
        if (!status) return;
        status.innerHTML = msg;
        status.classList.toggle("is-error", !!isError);
      }

      if (file) {
        var result = form.querySelector(".file-result .text");
        file.addEventListener("change", function () {
          var limit = +file.dataset.limit || 5, max = (+file.dataset.maxsize || 8) * 1024 * 1024;
          var files = Array.prototype.slice.call(file.files);
          var bad = files.filter(function (f) { return f.size > max; });
          if (files.length > limit) { say("Please choose up to " + limit + " photos.", true); file.value = ""; files = []; }
          else if (bad.length) { say(bad[0].name + " is larger than " + (max / 1048576) + " MB.", true); file.value = ""; files = []; }
          else say("");
          if (result) result.textContent = files.map(function (f) { return f.name; }).join(", ");
          form.classList.toggle("has-files", files.length > 0);
        });
      }

      form.addEventListener("submit", function (e) {
        e.preventDefault();
        if (!form.reportValidity()) return;
        if (form.elements.website && form.elements.website.value) return; // bot
        if (!CFG.formEndpoint) {
          say('Sorry, online quotes aren’t switched on yet. Please call <a href="tel:01525552150">01525 552150</a>, ' +
              '<a href="https://api.whatsapp.com/send?phone=443300432546" target="_blank" rel="noopener">WhatsApp us</a> or email ' +
              '<a href="mailto:info@aquapond.co.uk">info@aquapond.co.uk</a>.', true);
          return;
        }
        var data = new FormData(form);
        data.delete("website");
        data.append("page", location.pathname);
        data.append("form", form.dataset.apForm || "contact");
        button.disabled = true;
        form.classList.add("sending");
        say("Sending…");
        fetch(CFG.formEndpoint, { method: "POST", body: data, headers: { Accept: "application/json" } })
          .then(function (r) {
            if (!r.ok) throw new Error("HTTP " + r.status);
            if (window.gtag) window.gtag("event", "generate_lead", { form: form.dataset.apForm });
            if (CFG.formSuccess) location.href = CFG.formSuccess;
            else { form.reset(); say("Thanks, we’ve got your message and will reply within one working day."); }
          })
          .catch(function () {
            say('Sorry, something went wrong sending your message. Please call <a href="tel:01525552150">01525 552150</a> ' +
                'or email <a href="mailto:info@aquapond.co.uk">info@aquapond.co.uk</a>.', true);
          })
          .then(function () { button.disabled = false; form.classList.remove("sending"); });
      });
    });
  }

  function ready(fn) {
    if (document.readyState !== "loading") fn(); else document.addEventListener("DOMContentLoaded", fn);
  }
  ready(function () { initNav(); initCookies(); initForms(); });
})();
