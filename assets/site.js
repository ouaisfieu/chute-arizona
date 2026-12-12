/* La chute de l'Arizona — amélioration progressive : le site reste lisible sans JavaScript. */
(function () {
  "use strict";

  // Menu replié sur petit écran
  var bouton = document.querySelector(".menu-bouton");
  var nav = document.getElementById("nav-principale");
  if (bouton && nav) {
    bouton.addEventListener("click", function () {
      var ouvert = nav.classList.toggle("ouvert");
      bouton.setAttribute("aria-expanded", ouvert ? "true" : "false");
    });
  }

  // Filtres de la frise chronologique
  var frise = document.querySelector("[data-frise]");
  var zoneFiltres = document.querySelector("[data-filtres]");
  if (!frise || !zoneFiltres) return;

  var elements = Array.prototype.slice.call(frise.querySelectorAll("li[data-annee]"));
  var titresAnnee = Array.prototype.slice.call(document.querySelectorAll("[data-titre-annee]"));
  var compteur = document.querySelector("[data-compteur]");
  var etat = { annee: "toutes", theme: "tous" };

  function appliquer() {
    var visibles = 0;
    var anneesVisibles = {};
    elements.forEach(function (li) {
      var okAnnee = etat.annee === "toutes" || li.getAttribute("data-annee") === etat.annee;
      var themes = (li.getAttribute("data-themes") || "").split(" ");
      var okTheme = etat.theme === "tous" || themes.indexOf(etat.theme) !== -1;
      var montre = okAnnee && okTheme;
      li.hidden = !montre;
      if (montre) {
        visibles += 1;
        anneesVisibles[li.getAttribute("data-annee")] = true;
      }
    });
    titresAnnee.forEach(function (h) {
      h.hidden = !anneesVisibles[h.getAttribute("data-titre-annee")];
    });
    if (compteur) {
      compteur.textContent = visibles + " événement" + (visibles > 1 ? "s" : "") + " affiché" + (visibles > 1 ? "s" : "") + " sur " + elements.length + ".";
    }
  }

  zoneFiltres.hidden = false;
  zoneFiltres.addEventListener("click", function (e) {
    var b = e.target.closest("button[data-filtre]");
    if (!b) return;
    var type = b.getAttribute("data-filtre");
    etat[type] = b.getAttribute("data-valeur");
    zoneFiltres.querySelectorAll('button[data-filtre="' + type + '"]').forEach(function (x) {
      x.setAttribute("aria-pressed", x === b ? "true" : "false");
    });
    appliquer();
  });
  appliquer();
})();
