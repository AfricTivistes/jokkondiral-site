"""Construit le site Jokkondiral (vitrine + consultation) dans dist/.

    python3 build.py                 site public : organisations anonymisées
    python3 build.py --avec-noms     garde le nom des organisations dans la consultation
    python3 build.py --artifact      vitrine pour l'artifact claude.ai (lien vers l'infographie publiée)

Sortie :
    dist/index.html                  vitrine
    dist/img/                        photos, captures, logos
    dist/consultation/index.html     infographie des réponses
"""
import json
import re
import shutil
import sys
from pathlib import Path

ICI = Path(__file__).parent
DIST = ICI / "dist"
AVEC_NOMS = "--avec-noms" in sys.argv
ARTIFACT = "--artifact" in sys.argv
LIEN_ARTIFACT = "https://claude.ai/artifact/Rzqfk9LTbi7TTtBzyBP84Z"

# data.json (versionné) est déjà anonymisé ; data.noms.json (local, ignoré par Git) garde les noms.
NOMS = ICI / "consultation" / "data.noms.json"
if AVEC_NOMS and not NOMS.exists():
    sys.exit("--avec-noms : consultation/data.noms.json absent")
DATA = json.loads((NOMS if AVEC_NOMS else ICI / "consultation" / "data.json").read_text())
R = DATA["reponses"]
N = len(R)


# ---------- chiffres de la vitrine ----------
def part(cle, valeurs):
    """% de répondants dont la réponse (simple ou multiple) contient une des valeurs."""
    n = 0
    for r in R:
        v = r.get(cle)
        v = v if isinstance(v, list) else [v]
        if any(x in valeurs for x in v):
            n += 1
    return round(100 * n / N)


pays = {r.get("pays") or r.get("pays_deduit") for r in R} - {None, ""}
langues = set()
for r in R:
    langues.update(r.get("langues") or [])

S = {
    "n": N,
    "pays": len(pays),
    "listePays": sorted(pays),
    "langues": len(langues),
    "coupures": part("menaces", ["Coupures internet"]),
    "intimidation": part("menaces", ["Intimidation / arrestation"]),
    "desinfo": part("menaces", ["Désinformation"]),
    "connexion": part("qualite_connexion", ["Variable selon zones", "Faible (2G/3G)", "Très faible (SMS)"]),
    "whatsapp": part("canaux_signalement", ["WhatsApp"]),
    "sms": part("canaux_signalement", ["SMS"]),
    "horodatage": part("horodatage", ["Obligatoire, non modifiable"]),
    "controle": part("priorite_controle", ["Auto-hébergement obligatoire", "Contrôle préféré"]),
    "carteDirect": part("visualisations_carto", ["Incidents en temps réel"]),
    "horsLigneNb": sum(1 for r in R if r.get("mode_offline") == "Critique"),
    "premiereFois": sum(1 for r in R if r.get("experience_annees") == "Première fois"),
    "experimentees": sum(1 for r in R if r.get("experience_annees") == "5 ans et +"),
    "grandsReseaux": sum(1 for r in R if r.get("nb_observateurs") == "200+"),
    "lienConsultation": LIEN_ARTIFACT if ARTIFACT else "consultation/",
}
# Garde-fou : le texte de la vitrine cite ces deux chiffres.
assert S["n"] == 45 and S["pays"] == 18, S


def sprite():
    """Icônes Lucide (ISC) du dossier icons/ en <symbol>, appelées par <use href="#i-nom">."""
    out = []
    for f in sorted((ICI / "vitrine" / "icons").glob("*.svg")):
        corps = "".join(re.findall(r"<(?:path|circle|rect|line|polyline|polygon|ellipse)[^>]*/>", f.read_text()))
        out.append(f'<symbol id="i-{f.stem}" viewBox="0 0 24 24">{corps}</symbol>')
    return '<svg width="0" height="0" style="position:absolute" aria-hidden="true">' + "".join(out) + "</svg>"


def vitrine():
    html = (ICI / "vitrine" / "template.html").read_text()
    html = html.replace("/*STATS*/{}", json.dumps(S, ensure_ascii=False))
    html = html.replace("<!--ICONS-->", sprite())
    for k, v in S.items():
        html = html.replace("{{" + k + "}}", str(v))
    assert "{{" not in html, "jeton non remplacé dans la vitrine"
    (DIST / "index.html").write_text(html)
    shutil.copytree(ICI / "vitrine" / "img", DIST / "img")


# ---------- infographie de la consultation ----------
def anonymiser(data):
    """Remplace le nom de chaque organisation par « Organisation · pays n°k », le retire des textes libres et efface la fonction du répondant."""
    data = json.loads(json.dumps(data))
    noms = sorted({r["org"] for r in data["reponses"] if r.get("org")}, key=len, reverse=True)
    compte = {}
    for r in data["reponses"]:
        p = r.get("pays") or r.get("pays_deduit") or "pays non précisé"
        compte[p] = compte.get(p, 0) + 1
        r["org"] = f"Organisation · {p} n°{compte[p]}"
        r["role"] = None  # fonction du répondant : identifiante avec le pays
        for cle, v in r.items():
            if cle != "org" and isinstance(v, str):
                for nom in noms:
                    if len(nom) > 3 and nom in v:
                        v = v.replace(nom, "[organisation]")
                r[cle] = v
    return data


def consultation():
    data = DATA if AVEC_NOMS else anonymiser(DATA)
    frag = (ICI / "consultation" / "template.html").read_text()
    frag = frag.replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    frag = frag.replace("Jokkoondiral", "Jokkondiral")  # orthographe de la charte, comme la vitrine
    titre = re.search(r"<title>.*?</title>", frag).group(0)
    frag = frag.replace(titre, "", 1)
    retour = ('<a href="../" style="position:fixed;bottom:16px;left:16px;box-shadow:0 4px 14px rgba(0,0,0,.25);z-index:50;background:#0D2218;color:#E8F5EE;'
              'font:600 14px/1 Helvetica,Arial,sans-serif;padding:10px 14px;border-radius:999px;text-decoration:none">'
              '← Jokkondiral</a>')
    page = ('<!DOCTYPE html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'{titre}\n<link rel="icon" href="../img/logo-icon.svg">\n'
            + frag.replace('<main id="top">', f'</head>\n<body>\n{retour}\n<main id="top">', 1)
            + "\n</body>\n</html>\n")
    assert "__DATA__" not in page and "</head>" in page
    if not AVEC_NOMS and NOMS.exists():
        for r in json.loads(NOMS.read_text())["reponses"]:
            if r.get("org") and len(r["org"]) > 3:
                assert r["org"] not in page, f"nom d'organisation resté dans la page : {r['org']}"
    (DIST / "consultation").mkdir()
    (DIST / "consultation" / "index.html").write_text(page)


if __name__ == "__main__" and "--anonymiser-donnees" in sys.argv:
    # Régénère consultation/data.json (versionné) depuis data.noms.json.
    (ICI / "consultation" / "data.json").write_text(
        json.dumps(anonymiser(json.loads(NOMS.read_text())), ensure_ascii=False, indent=1))
    sys.exit("consultation/data.json anonymisé")

if __name__ == "__main__":
    shutil.rmtree(DIST, ignore_errors=True)
    DIST.mkdir()
    vitrine()
    if not ARTIFACT:
        consultation()
    print(f"dist/ prêt ({'artifact' if ARTIFACT else 'site'}, organisations {'nommées' if AVEC_NOMS else 'anonymisées'})")
