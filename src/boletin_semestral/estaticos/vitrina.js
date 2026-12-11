// La vitrina: el carrusel de antes y después y los enlaces que resaltan lo que señalan.
// - Flechas, pestañas y las teclas ← → (con el carrusel enfocado) cambian de pantalla, con su
//   dirección, su contador y su «qué cambió»; la línea vuelve al medio.
// - El control deslizante (invisible, encima de la imagen) mueve la línea con el ratón, el dedo
//   o el teclado.
// - La primera vez que el carrusel se ve, la línea hace un vaivén corto que enseña que se arrastra.
// - Un enlace `a.resalta` a otra parte del boletín lleva hasta ella y la resalta un momento.
// Sin script se ve la primera pantalla con la línea al medio; con «reducir movimiento», nada se mueve solo.
(function () {
  if (!document.querySelector) return;
  document.documentElement.classList.add("con-vitrina");
  var quieto = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  var cortar = function (comparador, valor) {
    comparador.style.setProperty("--corte", valor + "%");
    var control = comparador.querySelector(".comparador__control");
    if (control) control.setAttribute("aria-valuetext", "Antes " + valor + " %, después " + (100 - valor) + " %");
  };

  var pista = function (comparador) {
    if (quieto || !comparador) return;
    comparador.classList.remove("pista");
    void comparador.offsetWidth; // reinicia la animación si ya había corrido
    comparador.classList.add("pista");
  };

  document.querySelectorAll("[data-comparador]").forEach(function (comparador) {
    var control = comparador.querySelector(".comparador__control");
    if (!control) return;
    control.addEventListener("input", function () {
      comparador.classList.remove("pista");
      cortar(comparador, control.value);
    });
    comparador.addEventListener("animationend", function () { comparador.classList.remove("pista"); });
  });

  document.querySelectorAll("[data-carrusel]").forEach(function (carrusel) {
    var pantallas = Array.prototype.slice.call(carrusel.querySelectorAll(".pantalla"));
    var pestanas = Array.prototype.slice.call(carrusel.querySelectorAll(".carrusel__pestanas button"));
    var url = carrusel.querySelector("[data-url]");
    var cuenta = carrusel.querySelector("[data-cuenta]");
    var cambio = carrusel.querySelector(".carrusel__cambio");
    var actual = 0;
    // El carrusel recibe el foco (para las teclas ← →) solo cuando hay script que lo haga útil.
    if (pantallas.length > 1) carrusel.setAttribute("tabindex", "0");

    var ir = function (indice) {
      if (pantallas.length < 2) return;
      actual = (indice + pantallas.length) % pantallas.length;
      pantallas.forEach(function (p, k) { p.classList.toggle("activa", k === actual); });
      pestanas.forEach(function (b, k) {
        b.classList.toggle("activa", k === actual);
        b.setAttribute("aria-pressed", k === actual ? "true" : "false");
      });
      // En el celular las pestañas se desplazan de lado: la activa queda centrada a la vista.
      var activa = pestanas[actual];
      if (activa && activa.parentElement.scrollWidth > activa.parentElement.clientWidth) {
        var fila = activa.parentElement;
        fila.scrollTo({
          left: activa.offsetLeft - (fila.clientWidth - activa.offsetWidth) / 2,
          behavior: quieto ? "auto" : "smooth",
        });
      }
      var pantalla = pantallas[actual];
      if (url) url.textContent = pantalla.dataset.direccion;
      if (cuenta) cuenta.textContent = actual + 1 + " / " + pantallas.length;
      if (cambio) {
        var nombre = document.createElement("strong");
        nombre.textContent = pantalla.dataset.nombre + ".";
        var posicion = document.createElement("span");
        posicion.className = "solo-lector";
        posicion.textContent = " Pantalla " + (actual + 1) + " de " + pantallas.length + ".";
        cambio.textContent = "";
        cambio.appendChild(nombre);
        cambio.appendChild(document.createTextNode(" " + pantalla.dataset.cambio));
        cambio.appendChild(posicion);
      }
      var comparador = pantalla.querySelector("[data-comparador]");
      if (comparador) {
        var control = comparador.querySelector(".comparador__control");
        if (control) control.value = 50;
        cortar(comparador, 50);
        pista(comparador);
      }
    };

    carrusel.querySelectorAll("[data-ir]").forEach(function (boton) {
      boton.addEventListener("click", function () { ir(actual + Number(boton.dataset.ir)); });
    });
    pestanas.forEach(function (boton, k) {
      boton.addEventListener("click", function () { ir(k); });
    });
    carrusel.addEventListener("keydown", function (e) {
      // En el control deslizante, las flechas mueven la línea y no cambian de pantalla.
      if (e.target.classList && e.target.classList.contains("comparador__control")) return;
      if (e.key === "ArrowRight") { ir(actual + 1); e.preventDefault(); }
      else if (e.key === "ArrowLeft") { ir(actual - 1); e.preventDefault(); }
    });

    if (!quieto && "IntersectionObserver" in window) {
      var ver = new IntersectionObserver(function (entradas) {
        entradas.forEach(function (entrada) {
          if (!entrada.isIntersecting) return;
          ver.disconnect();
          pista(pantallas[actual].querySelector("[data-comparador]"));
        });
      }, { threshold: 0.5 });
      ver.observe(carrusel);
    }
  });

  document.querySelectorAll('a.resalta[href^="#"]').forEach(function (enlace) {
    enlace.addEventListener("click", function (e) {
      var destino = document.getElementById(enlace.getAttribute("href").slice(1));
      if (!destino) return;
      e.preventDefault();
      // Al comienzo del bloque (su scroll-margin-top deja libre la cabecera): un bloque más alto
      // que la ventana, centrado, quedaría con el título cortado.
      destino.scrollIntoView({ behavior: quieto ? "auto" : "smooth", block: "start" });
      destino.classList.remove("resaltado");
      void destino.offsetWidth;
      destino.classList.add("resaltado");
      window.setTimeout(function () { destino.classList.remove("resaltado"); }, 2000);
    });
  });
})();
