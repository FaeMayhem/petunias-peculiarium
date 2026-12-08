/* Marie's backstage gesture board. Not linked from anywhere. */
(function () {
  "use strict";
  function go() {
    var P = window.PeculiariumCurios, W = window.PeculiariumWonders;
    if (!P) return setTimeout(go, 200);
    var comps = function () { return P.companions(); };
    // the progress buttons only open for someone who has already earned the whole collection
    var gl = function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } };
    if (gl("pec-collector") === "1") { try { localStorage.setItem("pec-earned", "1"); } catch (e) {} }
    var earned = gl("pec-earned") === "1";
    if (!earned) {
      document.getElementById("bs-locked").hidden = false;
      document.querySelectorAll('#bs-progress button[data-do="found"]').forEach(function (b) { b.disabled = true; b.title = "Locked"; });
    }
    var ex = document.getElementById("bs-expr");
    ["normal", "happy", "curious", "surprised", "sleepy", "wink", "cross", "scream"].forEach(function (e) {
      ex.insertAdjacentHTML("beforeend", '<button data-do="expr" data-a="' + e + '">' + e.charAt(0).toUpperCase() + e.slice(1) + "</button>");
    });
    var es = document.getElementById("bs-escapes");
    var NAMES = { drift: "Drift", outOfJar: "Out of the jar", peekaboo: "Peekaboo", somersault: "Somersault", wave: "Wave goodbye" };
    P.escapes().forEach(function (n) { es.insertAdjacentHTML("beforeend", '<button data-do="escape" data-a="' + n + '">' + (NAMES[n] || n) + "</button>"); });
    var ms = document.getElementById("bs-messages");
    P.messages.forEach(function (m) {
      ms.insertAdjacentHTML("beforeend", '<button data-do="msg" data-a="' + m.id + '">' + (m.via === "board" ? "Board: " : "Necrophone: ") + m.text.slice(0, 26) + "…</button>");
    });
    document.querySelector("main").addEventListener("click", function (e) {
      var b = e.target.closest("button[data-do]");
      if (!b) return;
      var a = b.getAttribute("data-a");
      switch (b.getAttribute("data-do")) {
        case "summon": P.summon(a ? a.split(",") : []); break;
        case "gesture":
          comps().forEach(function (c) {
            if (a === "twirl" || a === "fan") { if (c.kind === "petunia") P.gesture(c, a); }
            else if (a === "tip" || a === "bow") { if (c.kind === "atticus") P.gesture(c, a); }
            else P.gesture(c, a);
          });
          if (!comps().length) alert("Summon a companion first.");
          break;
        case "scream": P.scream1(); if (!comps().some(function (c) { return c.kind === "petunia"; })) alert("Summon Petunia first."); break;
        case "expr": comps().forEach(function (c) { if (a !== "scream" || c.kind === "petunia") P.setExpr(c, a, 2500); }); break;
        case "ooo": P.ooo(); break;
        case "escape": P.escape(a, document.getElementById("bs-kind").value); break;
        case "dance": P.waltz(a, true); break;
        case "shoo": P.shoo(); break;
        case "parade": P.parade(a); break;
        case "reanimate": window.PeculiariumReanimate && window.PeculiariumReanimate.play(); break;
        case "ctag": if (P.companions().length < 2) { alert("Summon both first."); break; } P.tag(); break;
        case "paradox": if (!comps().length) { alert("Summon a companion first."); break; } P.paradox(a.split(",")); break;
        case "msg": P.receiveById(a); break;
        case "season": W && W.season(a); break;
        case "wx": var v = a.split(",").map(Number); W && W.weather(v[0], v[1], v[2]); break;
        case "witching": var on = !document.documentElement.classList.contains("witching"); if (W) W.witching(on); else document.documentElement.classList.toggle("witching"); break;
        case "found":
          if (!earned) break;
          var f = {}; P.specimens.slice(0, +a).forEach(function (s) { f[s.id] = Date.now(); });
          try { localStorage.setItem("pec-specimens", JSON.stringify(f)); if (+a >= P.specimens.length) localStorage.setItem("pec-collector", "1"); else localStorage.removeItem("pec-collector"); } catch (err) {}
          location.reload(); break;
        case "reset":
          if (confirm("Forget all finds, messages, companions and settings on this phone?")) {
            ["pec-specimens", "pec-collector", "pec-earned", "pec-messages", "pec-companions", "pec-visitors", "pec-theme-heard", "pec-theme-bg", "pec-last"].forEach(function (k) { try { localStorage.removeItem(k); } catch (err) {} });
            location.reload();
          }
          break;
      }
    });
  }
  if (document.readyState !== "loading") go(); else document.addEventListener("DOMContentLoaded", go);
})();
