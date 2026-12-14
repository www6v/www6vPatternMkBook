// mdBook + Mermaid: 把 ```mermaid 代码块渲染成图表
(function () {
  "use strict";

  function convert() {
    document.querySelectorAll("pre > code.language-mermaid").forEach(function (code) {
      var pre = code.parentElement;
      var div = document.createElement("div");
      div.className = "mermaid";
      div.textContent = code.textContent;
      pre.replaceWith(div);
    });
  }

  function run() {
    if (typeof window.mermaid === "undefined") return;
    convert();
    window.mermaid.initialize({
      startOnLoad: false,
      securityLevel: "strict",
      theme: document.body.classList.contains("navy") ? "dark" : "default",
    });
    if (window.mermaid.run) {
      window.mermaid.run({ querySelector: ".mermaid" }).catch(function (err) {
        console.error("mermaid render failed:", err);
      });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", run);
  } else {
    run();
  }
})();
