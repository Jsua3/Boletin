// Movimiento de la web: cada bloque se anima una sola vez, al llegar a él.
// - Las cifras y las fichas (proyectos, docentes, balance) aparecen y suben, escalonadas.
// - Los números cuentan hacia arriba desde que aparecen; antes muestran su valor final.
// - Las barras del balance y de prácticas crecen; los dibujos de trazo se dibujan solos.
// Sin script, con «reducir movimiento» o al imprimir, todo se ve quieto y en su estado final.
(function () {
  if (!("IntersectionObserver" in window)) return;
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  document.documentElement.classList.add("con-movimiento");
  var ver = new IntersectionObserver(function (entradas) {
    entradas.forEach(function (entrada) {
      if (!entrada.isIntersecting) return;
      entrada.target.classList.add("visible");
      ver.unobserve(entrada.target);
      if (entrada.target._contar) entrada.target._contar();
    });
  }, { threshold: 0.2 });

  var posicion = function (el) { return Array.prototype.indexOf.call(el.parentElement.children, el); };

  document.querySelectorAll(".cifra").forEach(function (cifra) { ver.observe(cifra); });

  // Barras que crecen, una tras otra dentro de su lista.
  document.querySelectorAll(".balance__fila, .indicador").forEach(function (fila) {
    var retraso = posicion(fila) * 90 + "ms";
    fila.querySelectorAll(".balance__pista i, .barra__valor").forEach(function (b) { b.style.transitionDelay = retraso; });
    ver.observe(fila);
  });

  // Fichas que suben, una tras otra.
  document.querySelectorAll(".proyecto, .docente, .monitor, .balance__cifra").forEach(function (ficha) {
    ficha.classList.add("anima-sube");
    ficha.style.transitionDelay = (posicion(ficha) % 6) * 80 + "ms";
    ver.observe(ficha);
  });

  // Dibujos que se trazan solos (los trazos punteados se quedan como están).
  document.querySelectorAll("svg.dibujo, svg.contraportada__paisaje").forEach(function (svg) {
    svg.querySelectorAll(".d-a, .d-r, .d-c").forEach(function (trazo) {
      if (trazo.getAttribute("stroke-dasharray")) return;
      trazo.setAttribute("pathLength", "1");
      trazo.setAttribute("data-trazo", "");
    });
    svg.classList.add("anima-trazo");
    ver.observe(svg);
  });

  // Números que cuentan hacia arriba.
  var numeros = [];
  document.querySelectorAll(".cifra__valor, .balance__cifra b").forEach(function (n) {
    var final = n.textContent.trim();
    var partes = final.match(/^(\d{1,3}(?:\.\d{3})+|\d+)(.*)$/);
    if (!partes) return;
    var meta = parseInt(partes[1].replace(/\./g, ""), 10);
    var cola = partes[2];
    var miles = partes[1].indexOf(".") > -1;
    var poner = function (v) {
      var t = String(v);
      if (miles) t = t.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
      n.textContent = t + cola;
    };
    n._terminar = function () { n._listo = true; n.textContent = final; };
    n._contar = function () {
      var inicio = null;
      var paso = function (t) {
        if (n._listo) return;
        if (inicio === null) inicio = t;
        var p = Math.min((t - inicio) / 1100, 1);
        poner(Math.round(meta * (1 - Math.pow(1 - p, 3))));
        if (p < 1) requestAnimationFrame(paso); else n._terminar();
      };
      requestAnimationFrame(paso);
    };
    numeros.push(n);
    ver.observe(n);
  });

  // Al imprimir (o al generar el PDF), todo número queda en su valor final.
  var terminar = function () { numeros.forEach(function (n) { n._terminar(); }); };
  window.addEventListener("beforeprint", terminar);
  var impresion = window.matchMedia("print");
  if (impresion.addEventListener) impresion.addEventListener("change", function (e) { if (e.matches) terminar(); });
})();
