/*
 * Expand control for Mermaid diagrams: opens the chart full-size in the
 * lightbox (GLightbox, copied into the site by the glightbox plugin).
 *
 * Loaded before the theme bundle on pages with a Mermaid diagram, so the
 * chart sources can be read before the theme replaces the code blocks with
 * the rendered charts (which it keeps in a closed shadow root).
 */
(function () {
  "use strict";

  var sources = Array.prototype.map.call(
    document.querySelectorAll("pre.mermaid"),
    function (pre) { return pre.textContent; }
  );
  var count = 0;

  function open(index, caption) {
    if (typeof mermaid === "undefined" || typeof GLightbox === "undefined") {
      return;
    }
    count += 1;
    mermaid.render("bgd-mermaid-zoom-" + count, sources[index]).then(function (result) {
      var box = document.createElement("div");
      box.className = "bgd-mermaid-zoom";
      box.innerHTML = result.svg;
      // 1.25 times the size on the page, at most the width of the window;
      // a tall chart scrolls inside the lightbox
      var svg = box.querySelector("svg");
      var viewBox = svg && svg.viewBox && svg.viewBox.baseVal;
      if (viewBox && viewBox.width) {
        svg.style.width = Math.round(viewBox.width * 1.25) + "px";
      }
      var lightbox = GLightbox({
        elements: [{ content: box, width: "95vw", height: "auto", title: caption || "" }],
        touchNavigation: true,
        openEffect: "zoom",
        closeEffect: "zoom"
      });
      lightbox.on("close", function () { setTimeout(function () { lightbox.destroy(); }, 400); });
      lightbox.open();
    });
  }

  function decorate() {
    var charts = document.querySelectorAll("div.mermaid");
    charts.forEach(function (chart, index) {
      if (chart.dataset.bgdZoom || index >= sources.length) {
        return;
      }
      chart.dataset.bgdZoom = "1";
      var button = document.createElement("button");
      button.type = "button";
      button.className = "bgd-diagram-expand";
      button.title = "Open full size";
      button.setAttribute("aria-label", "Open the diagram full size");
      button.innerHTML =
        '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true" fill="none" stroke="currentColor" ' +
        'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
        '<path d="M15 3h6v6M9 21H3v-6M21 3l-7 7M3 21l7-7"/></svg>';
      button.addEventListener("click", function () {
        open(index, chart.getAttribute("aria-label") || "");
      });
      // the chart is a shadow host, so the control goes into a wrapper next to it
      var wrapper = document.createElement("div");
      wrapper.className = "bgd-diagram-zoomable";
      chart.parentNode.insertBefore(wrapper, chart);
      wrapper.appendChild(chart);
      wrapper.appendChild(button);
    });
    return charts.length >= sources.length;
  }

  function start() {
    if (!sources.length || decorate()) {
      return;
    }
    var observer = new MutationObserver(function () {
      if (decorate()) {
        observer.disconnect();
      }
    });
    observer.observe(document.body, { childList: true, subtree: true });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", start);
  } else {
    start();
  }
}());
