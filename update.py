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
Nous sommes le {aujourdhui}. Agis comme le rédacteur en chef d'un grand média web spécialisé dans les parcs d'attractions mondiaux (style Parcs Actus).
Génère un objet JSON valide (UNIQUEMENT le JSON, sans balises markdown) avec cette structure exacte :
{{
  "une": {{
    "badge": "À LA UNE • MONDE",
    "titre": "Un titre accrocheur de type presse sur une grande nouveauté ou saison actuelle des grands parcs mondiaux",
    "resume": "Deux phrases captivantes qui donnent envie de lire l'article principal.",
    "parc": "Nom du parc concerné",
    "contenu_complet": "Un véritable article journalistique détaillé de 3 paragraphes (séparés par un double saut de ligne) avec des informations concrètes, chiffres, attractions phares et conseils de visite."
  }},
  "articles": [
    {{
      "categorie": "ACTUS",
      "parc": "Disneyland Paris",
      "pays": "France",
      "titre": "Titre journalistique sur l'actualité du moment à Disneyland Paris",
      "resume": "Résumé court de 2 lignes.",
      "contenu_complet": "Article complet de 3 paragraphes détaillant les spectacles, nouveautés, horaires saisonniers et astuces.",
      "photo_id": "1597466599360-3b9775841aec"
    }},
    {{
      "categorie": "NOUVEAUTÉS",
      "parc": "Parc Astérix",
      "pays": "France",
      "titre": "Titre journalistique sur l'actualité du Parc Astérix",
      "resume": "Résumé court de 2 lignes.",
      "contenu_complet": "Article complet de 3 paragraphes sur les saisons, attractions et bons plans.",
      "photo_id": "1513889961551-628c1e5e2ee9"
    }},
    {{
      "categorie": "EUROPE",
      "parc": "Europa-Park",
      "pays": "Allemagne",
      "titre": "Titre journalistique sur Europa-Park et Voltron",
      "resume": "Résumé court de 2 lignes.",
      "contenu_complet": "Article complet de 3 paragraphes sur le meilleur parc d'Europe, ses nouveautés et ses événements.",
      "photo_id": "1560713781-d00f6c18f388"
    }},
    {{
      "categorie": "ÉTATS-UNIS",
      "parc": "Universal Orlando Resort",
      "pays": "États-Unis",
      "titre": "Titre journalistique sur Universal Orlando et Epic Universe",
      "resume": "Résumé court de 2 lignes.",
      "contenu_complet": "Article complet de 3 paragraphes sur les parcs d'Orlando et leurs attractions spectaculaires.",
      "photo_id": "1575351881847-b3bf188d9d0a"
    }},
    {{
      "categorie": "ÉTATS-UNIS",
      "parc": "Walt Disney World",
      "pays": "États-Unis",
      "titre": "Titre journalistique sur Magic Kingdom et EPCOT en Floride",
      "resume": "Résumé court de 2 lignes.",
      "contenu_complet": "Article complet de 3 paragraphes sur l'actualité des parcs Disney en Floride.",
      "photo_id": "1505761671935-60b3a7427bad"
    }},
    {{
      "categorie": "ASIE",
      "parc": "Tokyo DisneySea & Universal Japan",
      "pays": "Japon",
      "titre": "Titre journalistique sur Fantasy Springs et Super Nintendo World au Japon",
      "resume": "Résumé court de 2 lignes.",
      "contenu_complet": "Article complet de 3 paragraphes sur les zones immersives les plus impressionnantes d'Asie.",
      "photo_id": "1545569341-9eb8b30979d9"
    }},
    {{
      "categorie": "EUROPE",
      "parc": "PortAventura & Efteling",
      "pays": "Espagne / Pays-Bas",
      "titre": "Titre journalistique sur les grands parcs européens incontournables",
      "resume": "Résumé court de 2 lignes.",
      "contenu_complet": "Article complet de 3 paragraphes comparant les saisons et nouveautés en Espagne et aux Pays-Bas.",
      "photo_id": "1536098561742-ca998e48cbcc"
    }},
    {{
      "categorie": "DOSSIER",
      "parc": "Futuroscope & Puy du Fou",
      "pays": "France",
      "titre": "Titre journalistique sur les nouveautés aquatiques et spectacles en France",
      "resume": "Résumé court de 2 lignes.",
      "contenu_complet": "Article complet de 3 paragraphes sur Aquascope, les nouveaux spectacles et les préparatifs des prochaines saisons.",
      "photo_id": "1533105079780-92b9be482077"
    }}
  ]
}}
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
)

raw_text = response.text.replace("```json", "").replace("```", "").strip()
data = json.loads(raw_text)

une = data["une"]
articles = data["articles"]

tw_cdn = "https://cdn." + "tailwindcss.com"
domaine_photo = "images" + "." + "unsplash" + "." + "com"
img_host = "https://" + domaine_photo + "/photo-"

articles_dict = {
    "une": {
        "titre": une["titre"],
        "categorie": une["badge"],
        "parc": une["parc"],
        "image": img_host + "1513889961551-628c1e5e2ee9?auto=format&fit=crop&w=1600&q=80",
        "contenu": une["contenu_complet"].replace("\n\n", el("br", self_closing=True) * 2)
    }
}

cards_html = ""
for idx, art in enumerate(articles):
    aid = f"art_{idx}"
    parc_nom = art.get("parc", "Parc d'attractions")
    pays_nom = art.get("pays", "Monde")
    cat_nom = art.get("categorie", "ACTUS")
    titre_art = art.get("titre", "Actualité du parc")
    resume_art = art.get("resume", "")
    contenu_art = art.get("contenu_complet", resume_art)
    photo_id = art.get("photo_id", "1513889961551-628c1e5e2ee9")

    img_u = img_host + photo_id + "?auto=format&fit=crop&w=900&q=80"
    articles_dict[aid] = {
        "titre": titre_art,
        "categorie": f"{cat_nom} • {pays_nom}",
        "parc": parc_nom,
        "image": img_u,
        "contenu": contenu_art.replace("\n\n", el("br", self_closing=True) * 2)
    }

    img_box = el("div", 'class="relative h-48 overflow-hidden bg-slate-200"',
        el("img", f'src="{img_u}" alt="{parc_nom}" class="w-full h-full object-cover group-hover:scale-105 transition duration-500"', self_closing=True) +
        el("span", 'class="absolute top-3 left-3 bg-red-600 text-white text-[11px] font-bold uppercase tracking-wider px-2.5 py-1 rounded"', cat_nom) +
        el("span", 'class="absolute bottom-3 right-3 bg-black/70 text-white text-xs px-2.5 py-1 rounded-full"', f"📍 {pays_nom}")
    )

    body_top = el("div", "",
        el("div", 'class="text-xs font-bold text-red-600 uppercase tracking-wide mb-1"', parc_nom) +
        el("h3", 'class="text-lg font-extrabold text-slate-900 leading-snug group-hover:text-red-600 transition"', titre_art) +
        el("p", 'class="mt-2.5 text-sm text-slate-600"', resume_art)
    )

    body_bot = el("div", 'class="mt-5 pt-4 border-t border-slate-100 flex items-center justify-between"',
        el("span", 'class="text-xs text-slate-400"', aujourdhui) +
        el("button", f'onclick="openArticle(\'{aid}\')" class="text-sm font-bold text-red-600 hover:text-red-700"', "Lire l'article →")
    )

    cards_html += el("article", f'data-cat="{cat_nom}" class="article-card group bg-white rounded-xl overflow-hidden shadow-sm hover:shadow-xl transition duration-300 border border-slate-100 flex flex-col"',
        img_box + el("div", 'class="p-5 flex-1 flex flex-col justify-between"', body_top + body_bot)
    )

nav_html = el("nav", 'class="sticky top-0 z-40 bg-white/95 backdrop-blur border-b border-slate-200 shadow-sm"',
    el("div", 'class="max-w-7xl mx-auto px-4 h-20 flex items-center justify-between"',
        el("a", 'href="#" onclick="filterCat(\'ALL\')" class="flex items-center gap-3"',
            el("div", 'class="w-10 h-10 rounded-full bg-red-600 flex items-center justify-center text-white font-black text-xl shadow"', "🎢") +
            el("div", "",
                el("span", 'class="text-2xl font-black tracking-tight text-slate-900"', "Parcs " + el("span", 'class="text-red-600"', "Monde")) +
                el("span", 'class="block text-[10px] font-bold tracking-widest text-slate-400 uppercase -mt-1"', "Votre guide quotidien des parcs")
            )
        ) +
        el("div", 'class="hidden md:flex items-center gap-6 text-xs font-bold tracking-wider uppercase text-slate-700"',
            el("button", 'onclick="filterCat(\'ALL\')" class="hover:text-red-600"', "À la une") +
            el("button", 'onclick="filterCat(\'ACTUS\')" class="hover:text-red-600"', "Actus") +
            el("button", 'onclick="filterCat(\'NOUVEAUTÉS\')" class="hover:text-red-600"', "Nouveautés") +
            el("button", 'onclick="filterCat(\'EUROPE\')" class="hover:text-red-600"', "Europe") +
            el("button", 'onclick="filterCat(\'ÉTATS-UNIS\')" class="hover:text-red-600"', "États-Unis") +
            el("button", 'onclick="filterCat(\'ASIE\')" class="hover:text-red-600"', "Asie")
        ) +
        el("input", 'type="text" id="searchBox" onkeyup="searchArticles()" placeholder="Rechercher un parc..." class="w-40 sm:w-56 px-4 py-2 text-xs bg-slate-100 border border-slate-200 rounded-full focus:outline-none focus:ring-2 focus:ring-red-500"', self_closing=True)
    )
)

hero_html = el("section", 'class="relative h-[520px] md:h-[580px] w-full overflow-hidden bg-slate-900"',
    el("img", f'src="{articles_dict["une"]["image"]}" alt="À la une" class="absolute inset-0 w-full h-full object-cover opacity-65"', self_closing=True) +
    el("div", 'class="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-900/50 to-transparent"', "") +
    el("div", 'class="relative max-w-7xl mx-auto px-4 h-full flex flex-col justify-end pb-14 text-white"',
        el("span", 'class="inline-block w-fit bg-red-600 text-white text-xs font-extrabold uppercase tracking-wider px-3 py-1 rounded mb-4"', f'{une["badge"]} • {aujourdhui}') +
        el("h1", 'class="text-3xl md:text-5xl font-black max-w-3xl leading-tight"', une["titre"]) +
        el("p", 'class="mt-4 text-slate-200 max-w-2xl text-base md:text-lg"', une["resume"]) +
        el("div", 'class="mt-6 flex flex-wrap items-center gap-4"',
            el("button", 'onclick="openArticle(\'une\')" class="bg-red-600 hover:bg-red-700 text-white font-bold px-6 py-3 rounded-lg shadow-lg transition"', "Lire l'article complet") +
el("span", 'class="text-xs text-slate-300"', "🤖 Édition automatique quotidienne")
)
)
)
main_html = el("main", 'class="max-w-7xl mx-auto px-4 py-12"',
el("div", 'class="flex items-end justify-between border-b border-slate-200 pb-4 mb-8"',
el("div", "",
el("span", 'class="text-xs font-bold text-red-600 uppercase tracking-widest"', "Actualités mondiales") +
el("h2", 'class="text-2xl md:text-3xl font-black text-slate-900 mt-1"', "Les dernières infos des grands parcs")
) +
el("span", 'class="text-xs text-slate-500 hidden sm:inline"', f"Édition du {aujourdhui}")
) +
el("div", 'id="grid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6"', cards_html)
)
modal_html = el("div", 'id="articleModal" class="hidden fixed inset-0 z-50 bg-black/75 backdrop-blur-sm flex items-center justify-center p-4"',
el("div", 'class="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto shadow-2xl"',
el("div", 'class="relative h-64 bg-slate-900"',
el("img", 'id="modalImg" src="" alt="" class="w-full h-full object-cover"', self_closing=True) +
el("button", 'onclick="closeArticle()" class="absolute top-4 right-4 w-10 h-10 rounded-full bg-black/70 text-white font-bold text-lg hover:bg-red-600"', "✕") +
el("div", 'class="absolute bottom-4 left-6"',
el("span", 'id="modalCat" class="bg-red-600 text-white text-xs font-bold uppercase px-3 py-1 rounded"', "") +
el("span", 'id="modalParc" class="ml-2 bg-black/70 text-white text-xs px-3 py-1 rounded-full"', "")
)
) +
el("div", 'class="p-6 md:p-8"',
el("h2", 'id="modalTitle" class="text-2xl md:text-3xl font-black text-slate-900 leading-tight"', "") +
el("div", 'id="modalBody" class="mt-6 text-slate-700 leading-relaxed space-y-4 text-base"', "") +
el("div", 'class="mt-8 pt-4 border-t border-slate-100 flex justify-between items-center"',
el("span", 'class="text-xs text-slate-400"', f"Parcs Monde Actus • {aujourdhui}") +
el("button", 'onclick="closeArticle()" class="bg-slate-900 text-white text-sm font-bold px-5 py-2.5 rounded-lg hover:bg-red-600"', "Fermer l'article")
)
)
)
)
footer_html = el("footer", 'class="bg-slate-950 text-slate-400 py-12 px-4 text-center text-sm"',
el("div", 'class="text-white font-black text-xl mb-2"', "🎢 Parcs " + el("span", 'class="text-red-500"', "Monde")) +
el("p", "", f"Webzine généré et mis à jour automatiquement par Intelligence Artificielle chaque jour ({aujourdhui}).")
)
js_code = f"""
const ARTICLES_DATA = {json.dumps(articles_dict, ensure_ascii=False)};
function openArticle(id) {{
const a = ARTICLES_DATA[id]; if (!a) return;
document.getElementById("modalImg").src = a.image;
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
el("title", "", f"Parcs Monde Actus - Guide quotidien ({aujourdhui})") +
el("script", f'src="{tw_cdn}"', "")
)
body_html = el("body", 'class="bg-slate-50 text-slate-900 font-sans antialiased"',
nav_html + hero_html + main_html + modal_html + footer_html + el("script", "", js_code)
)
full_doc = el("!DOCTYPE html", "", "", self_closing=True) + "\n" + el("html", 'lang="fr"', head_html + body_html)
with open("index.html", "w", encoding="utf-8") as f:
    f.write(full_doc)
