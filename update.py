import os
import datetime
import json
from google import genai

client = genai.Client()
aujourdhui = datetime.datetime.now().strftime("%d/%m/%Y")

def el(name, attrs="", content="", self_closing=False):
    lt = chr(60)
    gt = chr(62)
    attr_str = f" {attrs}" if attrs else ""
    if self_closing:
        return f"{lt}{name}{attr_str}{gt}"
    return f"{lt}{name}{attr_str}{gt}{content}{lt}/{name}{gt}"

prompt = f"""
Nous sommes le {aujourdhui}. Agis comme le rédacteur en chef d'un grand média web spécialisé dans les parcs d'attractions mondiaux.
Génère un objet JSON valide (UNIQUEMENT le JSON, sans balises markdown) avec cette structure exacte :
{{
  "une": {{
    "badge": "À LA UNE • MONDE",
    "titre": "Un titre accrocheur de type presse sur une grande nouveauté ou saison actuelle des grands parcs mondiaux",
    "resume": "Deux phrases captivantes qui donnent envie de lire l'article principal.",
    "parc": "Édition Spéciale Monde",
    "contenu_complet": "Un véritable article journalistique détaillé de 3 paragraphes (séparés par un double saut de ligne) avec des informations concrètes, chiffres, attractions phares et conseils de visite."
  }},
  "articles": [
    {{
      "categorie": "FRANCE",
      "parc": "Disneyland Paris",
      "pays": "France",
      "titre": "Titre journalistique sur l'actualité du moment à Disneyland Paris",
      "resume": "Résumé court de 2 lignes sur les saisons, spectacles ou nouveautés.",
      "contenu_complet": "Article complet de 3 paragraphes détaillant les spectacles, nouveautés, horaires saisonniers et astuces."
    }},
    {{
      "categorie": "FRANCE",
      "parc": "Parc Astérix",
      "pays": "France",
      "titre": "Titre journalistique sur l'actualité du Parc Astérix",
      "resume": "Résumé court de 2 lignes sur les attractions et événements.",
      "contenu_complet": "Article complet de 3 paragraphes sur les saisons, attractions et bons plans."
    }},
    {{
      "categorie": "EUROPE",
      "parc": "Europa-Park",
      "pays": "Allemagne",
      "titre": "Titre journalistique sur Europa-Park et Voltron",
      "resume": "Résumé court de 2 lignes sur le meilleur parc d'Europe.",
      "contenu_complet": "Article complet de 3 paragraphes sur Europa-Park, ses nouveautés et ses événements."
    }},
    {{
      "categorie": "ÉTATS-UNIS",
      "parc": "Universal Orlando Resort",
      "pays": "États-Unis",
      "titre": "Titre journalistique sur Universal Orlando et Epic Universe",
      "resume": "Résumé court de 2 lignes sur les parcs d'Orlando.",
      "contenu_complet": "Article complet de 3 paragraphes sur les parcs d'Orlando et leurs attractions spectaculaires."
    }},
    {{
      "categorie": "ÉTATS-UNIS",
      "parc": "Walt Disney World",
      "pays": "États-Unis",
      "titre": "Titre journalistique sur Magic Kingdom et EPCOT en Floride",
      "resume": "Résumé court de 2 lignes sur les parcs Disney en Floride.",
      "contenu_complet": "Article complet de 3 paragraphes sur l'actualité des parcs Disney en Floride."
    }},
    {{
      "categorie": "ASIE",
      "parc": "Tokyo DisneySea & Universal Japan",
      "pays": "Japon",
      "titre": "Titre journalistique sur Fantasy Springs et Super Nintendo World au Japon",
      "resume": "Résumé court de 2 lignes sur les parcs majeurs d'Asie.",
      "contenu_complet": "Article complet de 3 paragraphes sur les zones immersives les plus impressionnantes d'Asie."
    }},
    {{
      "categorie": "EUROPE",
      "parc": "PortAventura & Efteling",
      "pays": "Espagne / Pays-Bas",
      "titre": "Titre journalistique sur les grands parcs européens incontournables",
      "resume": "Résumé court de 2 lignes sur l'Espagne et les Pays-Bas.",
      "contenu_complet": "Article complet de 3 paragraphes comparant les saisons et nouveautés en Espagne et aux Pays-Bas."
    }},
    {{
      "categorie": "FRANCE",
      "parc": "Futuroscope & Puy du Fou",
      "pays": "France",
      "titre": "Titre journalistique sur les nouveautés aquatiques et spectacles en France",
      "resume": "Résumé court de 2 lignes sur Aquascope et les grands spectacles.",
      "contenu_complet": "Article complet de 3 paragraphes sur Aquascope, les nouveaux spectacles et les préparatifs des prochaines saisons."
    }}
  ]
}}
"""

response = None
for modele in ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite", "gemini-2.5-flash"]:
    try:
        response = client.models.generate_content(model=modele, contents=prompt)
        break
    except Exception:
        continue

raw_text = response.text.replace("```json", "").replace("```", "").strip()
data = json.loads(raw_text)

une = data.get("une", {})
articles = data.get("articles", [])

articles_dict = {
    "une": {
        "titre": une.get("titre", "À la une des parcs mondiaux"),
        "categorie": une.get("badge", "À LA UNE"),
        "parc": une.get("parc", "Monde"),
        "contenu": une.get("contenu_complet", "").replace("\n\n", el("br", self_closing=True) * 2)
    }
}

cards_html = ""
for idx, art in enumerate(articles):
    aid = f"art_{idx}"
    parc_nom = art.get("parc", "Parc d'attractions")
    pays_nom = art.get("pays", "Monde")
    cat_nom = art.get("categorie", "FRANCE").upper()
    titre_art = art.get("titre", "Actualité du parc")
    resume_art = art.get("resume", "")
    contenu_art = art.get("contenu_complet", resume_art)

    articles_dict[aid] = {
        "titre": titre_art,
        "categorie": f"{cat_nom} • {pays_nom}",
        "parc": parc_nom,
        "contenu": contenu_art.replace("\n\n", el("br", self_closing=True) * 2)
    }

    header_card = el("div", 'class="card-top"',
        el("span", 'class="badge"', cat_nom) +
        el("span", 'class="pays"', pays_nom)
    )

    body_top = el("div", "",
        header_card +
        el("div", 'class="parc-name"', parc_nom) +
        el("h3", "", titre_art) +
        el("p", "", resume_art)
    )

    body_bot = el("div", 'class="card-foot"',
        el("span", "", f"Édition du {aujourdhui}") +
        el("button", f'onclick="openArticle(\'{aid}\')"', "Lire l'article →")
    )

    cards_html += el("article", f'data-cat="{cat_nom}" class="article-card"',
        body_top + body_bot
    )

nav_html = el("nav", "",
    el("div", 'class="nav-inner"',
        el("a", 'href="#" onclick="filterCat(\'ALL\')" class="brand"',
            el("div", 'class="logo-box"', "🎢") +
            el("div", "",
                el("span", 'class="brand-title"', "Parcs " + el("span", 'class="red"', "Monde")) +
                el("span", 'class="brand-sub"', "Le quotidien des parcs d'attractions")
            )
        ) +
        el("div", 'class="nav-links"',
            el("button", 'onclick="filterCat(\'ALL\')"', "Tout") +
            el("button", 'onclick="filterCat(\'FRANCE\')"', "France") +
            el("button", 'onclick="filterCat(\'EUROPE\')"', "Europe") +
            el("button", 'onclick="filterCat(\'ÉTATS-UNIS\')"', "États-Unis") +
            el("button", 'onclick="filterCat(\'ASIE\')"', "Asie")
        ) +
        el("input", 'type="text" id="searchBox" onkeyup="searchArticles()" placeholder="Rechercher un parc..."', self_closing=True)
    )
)

hero_html = el("section", 'class="hero"',
    el("div", 'class="hero-inner"',
        el("div", 'class="hero-content"',
            el("div", 'class="hero-meta"',
                el("span", 'class="hero-badge"', une.get("badge", "À LA UNE")) +
                el("span", 'class="hero-date"', f"Mise à jour quotidienne • {aujourdhui}")
            ) +
            el("h1", "", une.get("titre", "")) +
            el("p", "", une.get("resume", "")) +
            el("button", 'onclick="openArticle(\'une\')" class="hero-btn"', "Lire le dossier complet →")
        )
    )
)

main_html = el("main", "",
    el("div", 'class="section-head"',
        el("div", "",
            el("span", 'class="kicker"', "Tour d'horizon mondial") +
            el("h2", "", "Les dernières infos des grands parcs")
        ) +
        el("span", 'class="edition-tag"', f"Édition du {aujourdhui}")
    ) +
    el("div", 'id="grid"', cards_html)
)

modal_html = el("div", 'id="articleModal" class="hidden"',
    el("div", 'class="modal-box"',
        el("div", 'class="modal-head"',
            el("div", "",
                el("span", 'id="modalCat"', "") +
                el("span", 'id="modalParc"', "")
            ) +
            el("button", 'onclick="closeArticle()" class="close-x"', "✕")
        ) +
        el("h2", 'id="modalTitle"', "") +
        el("div", 'id="modalBody"', "") +
        el("div", 'class="modal-foot"',
            el("span", "", f"Parcs Monde • Édition du {aujourdhui}") +
            el("button", 'onclick="closeArticle()" class="close-btn"', "Fermer l'article")
        )
    )
)

footer_html = el("footer", "",
    el("div", 'class="foot-logo"', "🎢 Parcs " + el("span", 'class="red"', "Monde")) +
    el("p", "", f"Webzine éditorial généré et mis à jour automatiquement chaque jour ({aujourdhui}).")
)

css_code = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #f1f5f9; color: #0f172a; line-height: 1.5; }
.red { color: #dc2626; }
nav { position: sticky; top: 0; z-index: 40; background: #ffffff; border-bottom: 1px solid #e2e8f0; box-shadow: 0 2px 10px rgba(0,0,0,0.04); }
.nav-inner { max-width: 1200px; margin: 0 auto; padding: 0 20px; height: 76px; display: flex; align-items: center; justify-content: space-between; gap: 15px; }
.brand { display: flex; align-items: center; gap: 12px; text-decoration: none; color: inherit; }
.logo-box { width: 42px; height: 42px; border-radius: 10px; background: #dc2626; color: #fff; display: flex; align-items: center; justify-content: center; font-size: 22px; }
.brand-title { font-size: 22px; font-weight: 900; letter-spacing: -0.5px; display: block; }
Utilisez le code avec précaution.
.brand-sub { display: block; font-size: 10px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; color: #64748b; }
.nav-links { display: flex; gap: 18px; }
.nav-links button { background: none; border: none; font-size: 12px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.5px; color: #475569; cursor: pointer; }
.nav-links button:hover { color: #dc2626; }
#searchBox { padding: 9px 16px; border-radius: 99px; border: 1px solid #cbd5e1; background: #f8fafc; font-size: 13px; width: 210px; }
.hero { background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); color: #ffffff; border-bottom: 5px solid #dc2626; padding: 64px 20px; }
.hero-inner { max-width: 1200px; margin: 0 auto; }
.hero-content { max-width: 780px; }
.hero-meta { margin-bottom: 18px; display: flex; align-items: center; gap: 12px; flex-wrap: wrap; }
.hero-badge { background: #dc2626; color: #fff; font-size: 11px; font-weight: 800; text-transform: uppercase; letter-spacing: 1px; padding: 5px 12px; border-radius: 6px; }
.hero-date { font-size: 12px; color: #94a3b8; }
.hero h1 { font-size: 38px; font-weight: 900; line-height: 1.15; margin-bottom: 18px; }
.hero p { font-size: 18px; color: #cbd5e1; margin-bottom: 28px; }
.hero-btn { background: #dc2626; color: #fff; border: none; padding: 14px 26px; border-radius: 8px; font-size: 15px; font-weight: 800; cursor: pointer; box-shadow: 0 4px 14px rgba(220,38,38,0.4); }
.hero-btn:hover { background: #b91c1c; }
main { max-width: 1200px; margin: 0 auto; padding: 48px 20px; }
.section-head { display: flex; justify-content: space-between; align-items: flex-end; border-bottom: 2px solid #e2e8f0; padding-bottom: 16px; margin-bottom: 32px; }
.kicker { color: #dc2626; font-size: 12px; font-weight: 800; text-transform: uppercase; letter-spacing: 1px; }
.section-head h2 { font-size: 28px; font-weight: 900; margin-top: 4px; }
.edition-tag { font-size: 12px; color: #64748b; }
#grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(270px, 1fr)); gap: 24px; }
.article-card { background: #ffffff; border-radius: 14px; padding: 24px; border: 1px solid #e2e8f0; border-top: 5px solid #dc2626; box-shadow: 0 4px 12px rgba(0,0,0,0.04); display: flex; flex-direction: column; justify-content: space-between; transition: transform 0.2s, box-shadow 0.2s; }
.article-card:hover { transform: translateY(-4px); box-shadow: 0 12px 24px rgba(0,0,0,0.08); }
.article-card[data-cat="EUROPE"] { border-top-color: #2563eb; }
.article-card[data-cat="ÉTATS-UNIS"] { border-top-color: #4f46e5; }
.article-card[data-cat="ASIE"] { border-top-color: #059669; }
.card-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }
.badge { background: #fef2f2; color: #dc2626; font-size: 11px; font-weight: 800; padding: 4px 10px; border-radius: 6px; }
.article-card[data-cat="EUROPE"] .badge { background: #eff6ff; color: #2563eb; }
.article-card[data-cat="ÉTATS-UNIS"] .badge { background: #eef2ff; color: #4f46e5; }
.article-card[data-cat="ASIE"] .badge { background: #ecfdf5; color: #059669; }
.pays { font-size: 12px; color: #64748b; font-weight: 600; }
.parc-name { font-size: 12px; font-weight: 800; text-transform: uppercase; color: #64748b; margin-bottom: 6px; }
.article-card h3 { font-size: 18px; font-weight: 800; color: #0f172a; line-height: 1.35; margin-bottom: 10px; }
.article-card p { font-size: 14px; color: #475569; }
.card-foot { margin-top: 20px; padding-top: 14px; border-top: 1px solid #f1f5f9; display: flex; justify-content: space-between; align-items: center; }
.card-foot span { font-size: 12px; color: #94a3b8; }
.card-foot button { background: none; border: none; color: #dc2626; font-size: 14px; font-weight: 800; cursor: pointer; }
#articleModal { position: fixed; inset: 0; z-index: 50; background: rgba(15,23,42,0.8); display: flex; align-items: center; justify-content: center; padding: 20px; }
#articleModal.hidden { display: none; }
.modal-box { background: #fff; border-radius: 16px; max-width: 680px; width: 100%; max-height: 88vh; overflow-y: auto; padding: 32px; border-top: 8px solid #dc2626; box-shadow: 0 25px 50px rgba(0,0,0,0.25); }
.modal-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
#modalCat { background: #fef2f2; color: #dc2626; font-size: 12px; font-weight: 800; padding: 4px 10px; border-radius: 6px; margin-right: 10px; }
#modalParc { font-size: 12px; font-weight: 800; color: #64748b; text-transform: uppercase; }
.close-x { background: #f1f5f9; color: #0f172a; border: none; width: 34px; height: 34px; border-radius: 50%; font-weight: 800; cursor: pointer; }
.close-btn { background: #0f172a; color: #fff; border: none; padding: 10px 18px; border-radius: 8px; font-weight: 700; cursor: pointer; }
#modalTitle { font-size: 26px; font-weight: 900; margin-bottom: 20px; line-height: 1.25; }
#modalBody { font-size: 16px; color: #334155; line-height: 1.7; border-top: 1px solid #e2e8f0; padding-top: 20px; }
.modal-foot { margin-top: 24px; padding-top: 16px; border-top: 1px solid #e2e8f0; display: flex; justify-content: space-between; align-items: center; font-size: 12px; color: #94a3b8; }
footer { background: #0f172a; color: #94a3b8; text-align: center; padding: 40px 20px; font-size: 13px; margin-top: 40px; }
.foot-logo { color: #fff; font-size: 20px; font-weight: 900; margin-bottom: 8px; }
@media (max-width: 768px) { .nav-links { display: none; } .hero h1 { font-size: 28px; } }
"""
js_code = f"""
const ARTICLES_DATA = {json.dumps(articles_dict, ensure_ascii=False)};
function openArticle(id) {{
const a = ARTICLES_DATA[id]; if (!a) return;
document.getElementById("modalCat").innerText = a.categorie;
document.getElementById("modalParc").innerText = a.parc;
document.getElementById("modalTitle").innerText = a.titre;
document.getElementById("modalBody").innerHTML = a.contenu;
document.getElementById("articleModal").classList.remove("hidden");
}}
function closeArticle() {{ document.getElementById("articleModal").classList.add("hidden"); }}
function filterCat(cat) {{
document.querySelectorAll(".article-card").forEach(c => {{
c.style.display = (cat === "ALL" || c.getAttribute("data-cat") === cat) ? "flex" : "none";
}});
}}
function searchArticles() {{
const q = document.getElementById("searchBox").value.toLowerCase();
document.querySelectorAll(".article-card").forEach(c => {{
c.style.display = c.innerText.toLowerCase().includes(q) ? "flex" : "none";
}});
}}
"""
head_html = el("head", "",
el("meta", 'charset="UTF-8"', self_closing=True) +
el("meta", 'name="viewport" content="width=device-width, initial-scale=1.0"', self_closing=True) +
el("title", "", f"Parcs Monde - Le quotidien des parcs d'attractions ({aujourdhui})") +
el("style", "", css_code)
)
body_html = el("body", "",
nav_html + hero_html + main_html + modal_html + footer_html + el("script", "", js_code)
)
full_doc = el("!DOCTYPE html", "", "", self_closing=True) + "\n" + el("html", 'lang="fr"', head_html + body_html)
with open("index.html", "w", encoding="utf-8") as f:
    f.write(full_doc)
