#!/usr/bin/env python3
"""Génère le site statique « La chute de l'Arizona ».

Usage : python3 src/build.py   (depuis la racine du dépôt)

Le script lit les fragments de contenu dans src/pages/*.html et le registre
des sources dans src/sources.json, puis écrit les pages HTML finales à la
racine du dépôt (prêtes pour GitHub Pages). Bibliothèque standard uniquement.

Syntaxe disponible dans les fragments :
  <!--meta {...} -->           métadonnées JSON sur la première ligne
  [[ref:id]] ou [[ref:a,b]]    appel de note vers une ou plusieurs sources
  [[graphique:sieges]]         graphique des sièges à la Chambre
  [[bibliographie]]            liste complète des sources (page Sources)
"""
from __future__ import annotations

import html
import json
import re
import sys
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
SRC = RACINE / "src"
URL_BASE = "https://ouaisfieu.github.io/chute-arizona/"
SITE = "La chute de l’Arizona"
SOUS_TITRE = "Encyclopédie de la crise du gouvernement De Wever (2025-2026)"
ETAT = "13 décembre 2026"
MOMENT = "mi-journée"
# Date de consultation par défaut des sources non datées (champ « consulte » pour la préciser)
CONSULTE_DEFAUT = "2026-12-12"

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
        "août", "septembre", "octobre", "novembre", "décembre"]

NAV = [
    ("index.html", "Accueil"),
    ("gouvernement.html", "Gouvernement"),
    ("chronologie.html", "Chronologie"),
    ("budget.html", "Budget"),
    ("chute.html", "La chute"),
    ("acteurs.html", "Acteurs"),
    ("suite.html", "Et maintenant ?"),
    ("glossaire.html", "Glossaire"),
    ("sources.html", "Sources"),
]

REF_RE = re.compile(r"\[\[ref:([a-z0-9\-,\s]+)\]\]")
META_RE = re.compile(r"^<!--meta\s+(\{.*?\})\s*-->\s*", re.S)


def date_fr(iso: str) -> str:
    if not iso:
        return "non datée"
    a, m, j = (int(x) for x in iso.split("-"))
    jour = "1er" if j == 1 else str(j)
    return f"{jour} {MOIS[m - 1]} {a}"


def esc(t: str) -> str:
    return html.escape(t, quote=True)


def charger_sources() -> dict:
    with open(SRC / "sources.json", encoding="utf-8") as f:
        return json.load(f)


def format_source(s: dict) -> str:
    """Notice bibliographique courte, au format HTML."""
    morceaux = []
    if s.get("auteur"):
        morceaux.append(esc(s["auteur"]) + ",")
    morceaux.append(
        f'« <a href="{esc(s["url"])}" rel="noopener" hreflang="{esc(s.get("langue", "fr"))}">'
        f'{esc(s["titre"])}</a> »,')
    morceaux.append(f"<cite>{esc(s['media'])}</cite>,")
    morceaux.append(date_fr(s["date"]) + "." if s.get("date")
                    else "consulté le " + date_fr(s.get("consulte", CONSULTE_DEFAUT)) + ".")
    extra = []
    if s.get("langue") and s["langue"] != "fr":
        extra.append({"en": "en anglais", "nl": "en néerlandais"}.get(s["langue"], s["langue"]))
    if s.get("acces"):
        extra.append(s["acces"])
    if s.get("note"):
        extra.append(s["note"])
    if extra:
        morceaux.append(f'<span class="src-extra">({esc(" ; ".join(extra))})</span>')
    return " ".join(morceaux)


# ---------------------------------------------------------------- graphique

COULEURS = {
    "nva": ("N-VA", "var(--p-nva)", "sombre"),
    "mr": ("MR", "var(--p-mr)", "clair"),
    "cdv": ("CD&V", "var(--p-cdv)", "clair"),
    "le": ("Les Engagés", "var(--p-le)", "clair"),
    "vooruit": ("Vooruit", "var(--p-vooruit)", "clair"),
    "anders": ("Anders", "var(--p-anders)", "clair"),
    "dedecker": ("J.-M. Dedecker (indépendant)", "var(--p-anders)", "clair"),
    "autres": ("Autres députés", "var(--p-autres)", "neutre"),
}


def barre(titre: str, segments: list[tuple[str, int]], legende: str) -> str:
    total = sum(n for _, n in segments)
    assert total == 150, (titre, total)
    morceaux = []
    for cle, n in segments:
        nom, coul, encre = COULEURS[cle]
        court = "LE" if cle == "le" else ("Dedecker" if cle == "dedecker" else nom)
        info = f"{nom} : {n} siège{'s' if n > 1 else ''}"
        nom_visible = f'<span class="seg-nom">{esc(court)} </span>' if n >= 14 else ""
        etiquette = f'<span class="seg-lab">{nom_visible}<b>{n}</b></span>' if n >= 5 else ""
        morceaux.append(
            f'<div class="seg seg-{encre}{" seg-texture" if cle == "dedecker" else ""}" '
            f'style="flex-grow:{n};--c:{coul}" title="{esc(info)}" tabindex="0" '
            f'aria-label="{esc(info)}">{etiquette}</div>')
    # Position du seuil de 76 sièges en tenant compte des espaces de 2 px entre segments
    ecarts = len(segments) - 1
    cumul, avant = 0, 0.0
    for _, n in segments[:-1]:
        cumul += n
        if cumul < 76:
            avant += 1
        elif cumul == 76:
            avant += 0.5
            break
        else:
            break
    position = f"calc((100% - {ecarts * 2}px) * 76 / 150 + {avant * 2:g}px - 1px)"
    return (
        f'<div class="barre-bloc"><p class="barre-titre">{titre}</p>'
        f'<div class="barre" role="img" aria-label="{esc(legende)}">'
        + "".join(morceaux)
        + f'<span class="seuil" style="left:{position}" aria-hidden="true"></span>'
        + "</div></div>")


def graphique_sieges() -> str:
    actuel = [("nva", 23), ("mr", 18), ("cdv", 11), ("le", 15), ("vooruit", 13), ("autres", 70)]
    alternatif = [("nva", 23), ("mr", 18), ("cdv", 11), ("le", 15), ("anders", 8),
                  ("dedecker", 1), ("autres", 74)]
    lignes_tableau = [
        ("N-VA", "23", "23", "24 élus en 2024 ; Jean-Marie Dedecker a quitté le groupe le 3 février 2025"),
        ("MR", "18", "18", "20 élus sur les listes MR en 2024 ; Alexia Bertrand (Open Vld) siège avec Anders, Michel De Maegd rejoint Les Engagés en janvier 2026"),
        ("CD&V", "11", "11", ""),
        ("Les Engagés", "15", "15", "14 élus en 2024, plus Michel De Maegd (ex-MR)"),
        ("Vooruit", "13", "—", "quitte la majorité dans ce scénario"),
        ("Anders (ex-Open Vld)", "—", "8", "7 élus en 2024 sous le nom Open Vld, plus Alexia Bertrand"),
        ("Jean-Marie Dedecker", "—", "1", "député indépendant"),
        ("<strong>Total majorité</strong>", "<strong>80</strong>", "<strong>76</strong>", "majorité absolue : 76 sièges sur 150"),
    ]
    tableau = "".join(
        f"<tr><th scope=\"row\">{a}</th><td class=\"num\">{b}</td><td class=\"num\">{c}</td><td>{d}</td></tr>"
        for a, b, c, d in lignes_tableau)
    legende = "".join(
        f'<li><span class="puce" style="--c:{COULEURS[k][1]}"></span>{esc(COULEURS[k][0])}</li>'
        for k in ["nva", "mr", "cdv", "le", "vooruit", "anders", "autres"])
    return f"""
<figure class="graphique" id="graphique-sieges">
  <figcaption>
    <strong>La majorité Arizona à la Chambre et la majorité de rechange évoquée en décembre 2026</strong>
    <span>Sièges sur 150 ; le trait vertical marque la majorité absolue (76 sièges).</span>
  </figcaption>
  <ul class="legende">{legende}</ul>
  {barre("Majorité Arizona (décompte de fin 2026) : 80 sièges", actuel,
         "Majorité Arizona : N-VA 23, MR 18, CD&V 11, Les Engagés 15, Vooruit 13, soit 80 sièges sur 150")}
  {barre("Majorité sans Vooruit évoquée en décembre 2026 : 76 sièges", alternatif,
         "Majorité de rechange : N-VA 23, MR 18, CD&V 11, Les Engagés 15, Anders 8, Jean-Marie Dedecker 1, soit 76 sièges sur 150")}
  <details class="tableau-donnees">
    <summary>Voir les données sous forme de tableau</summary>
    <div class="table-scroll">
    <table>
      <thead><tr><th scope="col">Groupe</th><th scope="col">Arizona</th><th scope="col">Sans Vooruit</th><th scope="col">Remarque</th></tr></thead>
      <tbody>{tableau}</tbody>
    </table>
    </div>
  </details>
</figure>"""


# ---------------------------------------------------------------- pages

def rendre_refs(corps: str, sources: dict, slug: str, citations: dict) -> tuple[str, str]:
    ordre: list[str] = []
    appels: dict[str, int] = {}

    def remplace(m: re.Match) -> str:
        ids = [i.strip() for i in m.group(1).split(",") if i.strip()]
        sorties = []
        for i in ids:
            if i not in sources:
                sys.exit(f"[{slug}] source inconnue : {i}")
            if i not in ordre:
                ordre.append(i)
            n = ordre.index(i) + 1
            appels[i] = appels.get(i, 0) + 1
            citations.setdefault(i, set()).add(slug)
            ancre = f"appel-{n}-{appels[i]}"
            sorties.append(f'<a href="#note-{n}" id="{ancre}" class="appel">[{n}]</a>')
        return f'<sup class="ref">{"".join(sorties)}</sup>'

    corps = REF_RE.sub(remplace, corps)
    if not ordre:
        return corps, ""
    items = []
    for n, i in enumerate(ordre, 1):
        retours = " ".join(
            f'<a href="#appel-{n}-{k}" class="retour" aria-label="Retour à l’appel {n}.{k}">↑{"" if appels[i] == 1 else chr(96 + k)}</a>'
            for k in range(1, appels[i] + 1))
        items.append(f'<li id="note-{n}">{retours} {format_source(sources[i])}</li>')
    notes = ('<section class="notes" aria-labelledby="titre-notes">'
             '<h2 id="titre-notes">Notes et références</h2>'
             f'<ol>{"".join(items)}</ol></section>')
    return corps, notes


def bibliographie(sources: dict, citations: dict, titres: dict) -> str:
    groupes: dict[str, list[tuple[str, dict]]] = {}
    for i, s in sources.items():
        cle = s["date"][:7] if s.get("date") else "0000"
        groupes.setdefault(cle, []).append((i, s))
    blocs = []
    for cle in sorted(groupes, reverse=True):
        if cle == "0000":
            titre = "Ouvrages de référence et sources non datées"
        else:
            a, m = cle.split("-")
            titre = f"{MOIS[int(m) - 1].capitalize()} {a}"
        lignes = []
        for i, s in sorted(groupes[cle], key=lambda x: x[1].get("date", ""), reverse=True):
            pages = sorted(citations.get(i, []), key=lambda p: [n for n, _ in NAV].index(p) if p in [n for n, _ in NAV] else 99)
            cite = ", ".join(f'<a href="{p}">{esc(titres[p])}</a>' for p in pages) or "—"
            lignes.append(f'<li id="src-{i}">{format_source(s)} <span class="cite-dans">Cité dans : {cite}</span></li>')
        blocs.append(f'<h3>{titre}</h3><ul class="biblio">{"".join(lignes)}</ul>')
    return "".join(blocs)


def gabarit(slug: str, meta: dict, corps: str, notes: str) -> str:
    courant = ' aria-current="page"'
    nav = "".join(
        f'<li><a href="{href}"{courant if href == slug else ""}>{esc(lab)}</a></li>'
        for href, lab in NAV)
    noms = [n for n, _ in NAV]
    pied_nav = ""
    if slug in noms:
        k = noms.index(slug)
        prec = NAV[k - 1] if k > 0 else None
        suiv = NAV[k + 1] if k + 1 < len(NAV) else None
        pied_nav = '<nav class="suite-lecture" aria-label="Lecture suivie">'
        if prec:
            pied_nav += f'<a class="prec" href="{prec[0]}"><span>Page précédente</span>{esc(prec[1])}</a>'
        if suiv:
            pied_nav += f'<a class="suiv" href="{suiv[0]}"><span>Page suivante</span>{esc(suiv[1])}</a>'
        pied_nav += "</nav>"
    titre_doc = meta["titre"] if slug == "index.html" else f'{meta["titre"]} — {SITE}'
    canon = URL_BASE + ("" if slug == "index.html" else slug)
    robots = '<meta name="robots" content="noindex">' if slug == "404.html" else ""
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titre_doc)}</title>
<meta name="description" content="{esc(meta['description'])}">
{robots}
<link rel="canonical" href="{canon}">
<meta property="og:type" content="article">
<meta property="og:locale" content="fr_BE">
<meta property="og:site_name" content="{esc(SITE)}">
<meta property="og:title" content="{esc(meta['titre'])}">
<meta property="og:description" content="{esc(meta['description'])}">
<meta property="og:url" content="{canon}">
<meta name="theme-color" content="#16325c">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="assets/style.css">
<script>document.documentElement.classList.add("js");</script>
<script src="assets/site.js" defer></script>
</head>
<body>
<a class="evitement" href="#contenu">Aller au contenu</a>
<header class="entete">
  <div class="entete-int">
    <a class="marque" href="index.html">
      <img src="assets/favicon.svg" alt="" width="40" height="40">
      <span><strong>{esc(SITE)}</strong><small>{esc(SOUS_TITRE)}</small></span>
    </a>
    <button class="menu-bouton" type="button" aria-expanded="false" aria-controls="nav-principale">Menu</button>
  </div>
  <nav id="nav-principale" class="nav" aria-label="Navigation principale"><ul>{nav}</ul></nav>
</header>
<main id="contenu" class="page">
<article class="article">
<header class="article-entete">
  <p class="surtitre">{esc(meta.get('surtitre', 'Encyclopédie'))}</p>
  <h1>{esc(meta['titre'])}</h1>
  <p class="maj">État des connaissances au {ETAT} ({MOMENT}) · <a href="sources.html#methode">Méthode</a></p>
</header>
{corps}
{notes}
{pied_nav}
</article>
</main>
<footer class="pied">
  <div class="pied-int">
    <p><strong>{esc(SITE)}</strong> — site encyclopédique indépendant, rédigé à partir de sources publiques citées en notes. Les faits rapportés s’arrêtent au {ETAT}. Les points incertains ou contradictoires entre sources sont signalés par la mention <span class="incertain">à vérifier</span>.</p>
    <p>Une erreur, une source manquante ? <a href="https://github.com/ouaisfieu/chute-arizona/issues">Signalez-la sur GitHub</a>. · <a href="sources.html">Sources et méthode</a> · <a href="glossaire.html">Glossaire</a></p>
  </div>
</footer>
</body>
</html>
"""


def main() -> None:
    sources = charger_sources()
    pages = []
    for chemin in sorted((SRC / "pages").glob("*.html")):
        brut = chemin.read_text(encoding="utf-8")
        m = META_RE.match(brut)
        if not m:
            sys.exit(f"{chemin.name} : métadonnées manquantes")
        meta = json.loads(m.group(1))
        pages.append((meta["slug"], meta, brut[m.end():]))

    titres = {slug: dict(NAV).get(slug, meta["titre"]) for slug, meta, _ in pages}
    citations: dict[str, set] = {}
    rendus = {}
    for slug, meta, corps in pages:
        corps = corps.replace("[[graphique:sieges]]", graphique_sieges())
        corps, notes = rendre_refs(corps, sources, slug, citations)
        rendus[slug] = (meta, corps, notes)

    for slug, (meta, corps, notes) in rendus.items():
        if "[[bibliographie]]" in corps:
            corps = corps.replace("[[bibliographie]]", bibliographie(sources, citations, titres))
        (RACINE / slug).write_text(gabarit(slug, meta, corps, notes), encoding="utf-8")
        print("écrit", slug)

    inutilisees = sorted(set(sources) - set(citations))
    if inutilisees:
        print("avertissement : sources jamais citées :", ", ".join(inutilisees))

    urls = [URL_BASE + ("" if s == "index.html" else s) for s, _ in NAV]
    plan = "".join(f"<url><loc>{u}</loc><lastmod>{date(2026, 12, 12).isoformat()}</lastmod></url>" for u in urls)
    (RACINE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{plan}</urlset>\n',
        encoding="utf-8")
    print("écrit sitemap.xml")


if __name__ == "__main__":
    main()
