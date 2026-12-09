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

for modele in ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite", "gemini-2.5-flash"]:
    try:
        response = client.models.generate_content(model=modele, contents=prompt)
        break
    except Exception as e:
        print(f"Modèle {modele} occupé, essai du suivant...")

raw_text = response.text.replace("```json", "").replace("```", "").strip()
data = json.loads(raw_text)

une = data.get("une", {})
articles = data.get("articles", [])

tw_cdn = "https://" + "cdn." + "tailwindcss.com"

articles_dict = {
    "une": {
        "titre": une.get("titre", "À la une des parcs mondiaux"),
        "categorie": une.get("badge", "À LA UNE"),
        "parc": une.get("parc", "Monde"),
        "contenu": une.get("contenu_complet", "").replace("\n\n", el("br", self_closing=True) * 2)
    }
}

couleurs_cat = {
    "FRANCE": ("border-red-600", "bg-red-50 text-red-700"),
    "EUROPE": ("border-blue-600", "bg-blue-50 text-blue-700"),
    "ÉTATS-UNIS": ("border-indigo-600", "bg-indigo-50 text-indigo-700"),
    "ASIE": ("border-emerald-600", "bg-emerald-50 text-emerald-700")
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

    border_col, badge_col = couleurs_cat.get(cat_nom, ("border-slate-800", "bg-slate-100 text-slate-700"))

    articles_dict[aid] = {
        "titre": titre_art,
        "categorie": f"{cat_nom} • {pays_nom}",
        "parc": parc_nom,
        "contenu": contenu_art.replace("\n\n", el("br", self_closing=True) * 2)
    }

    header_card = el("div", 'class="flex items-center justify-between gap-2 mb-3"',
        el("span", f'class="{badge_col} text-[11px] font-extrabold uppercase tracking-wider px-2.5 py-1 rounded-md"', cat_nom) +
        el("span", 'class="text-xs font-medium text-slate-400"', pays_nom)
    )

    body_top = el("div", "",
        header_card +
        el("div", 'class="text-xs font-bold text-slate-500 uppercase tracking-wide mb-1"', parc_nom) +
        el("h3", 'class="text-lg font-extrabold text-slate-900 leading-snug group-hover:text-red-600 transition"', titre_art) +
        el("p", 'class="mt-3 text-sm text-slate-600 leading-relaxed"', resume_art)
    )

    body_bot = el("div", 'class="mt-6 pt-4 border-t border-slate-100 flex items-center justify-between"',
        el("span", 'class="text-xs text-slate-400"', f"Édition du {aujourdhui}") +
        el("button", f'onclick="openArticle(\'{aid}\')" class="text-sm font-bold text-red-600 hover:text-red-700"', "Lire l'article →")
    )

    cards_html += el("article", f'data-cat="{cat_nom}" class="article-card group bg-white rounded-xl p-6 shadow-sm hover:shadow-lg transition duration-300 border border-slate-200/80 border-t-4 {border_col} flex flex-col justify-between"',
        body_top + body_bot
    )

nav_html = el("nav", 'class="sticky top-0 z-40 bg-white/95 backdrop-blur border-b border-slate-200"',
    el("div", 'class="max-w-7xl mx-auto px-4 h-20 flex items-center justify-between"',
        el("a", 'href="#" onclick="filterCat(\'ALL\')" class="flex items-center gap-3"',
            el("div", 'class="w-10 h-10 rounded-lg bg-red-600 flex items-center justify-center text-white font-black text-xl shadow-sm"', "🎢") +
            el("div", "",
                el("span", 'class="text-2xl font-black tracking-tight text-slate-900"', "Parcs " + el("span", 'class="text-red-600"', "Monde")) +
                el("span", 'class="block text-[10px] font-bold tracking-widest text-slate-400 uppercase -mt-1"', "Le quotidien des parcs d'attractions")
            )
        ) +
        el("div", 'class="hidden md:flex items-center gap-6 text-xs font-bold tracking-wider uppercase text-slate-600"',
            el("button", 'onclick="filterCat(\'ALL\')" class="hover:text-red-600 transition"', "Tout") +
            el("button", 'onclick="filterCat(\'FRANCE\')" class="hover:text-red-600 transition"', "France") +
            el("button", 'onclick="filterCat(\'EUROPE\')" class="hover:text-red-600 transition"', "Europe") +
            el("button", 'onclick="filterCat(\'ÉTATS-UNIS\')" class="hover:text-red-600 transition"', "États-Unis") +
            el("button", 'onclick="filterCat(\'ASIE\')" class="hover:text-red-600 transition"', "Asie")
        ) +
        el("input", 'type="text" id="searchBox" onkeyup="searchArticles()" placeholder="Rechercher un parc..." class="w-40 sm:w-56 px-4 py-2 text-xs bg-slate-100 border border-slate-200 rounded-full focus:outline-none focus:ring-2 focus:ring-red-500"', self_closing=True)
    )
)

hero_html = el("section", 'class="bg-slate-900 text-white border-b-4 border-red-600"',
    el("div", 'class="max-w-7xl mx-auto px-4 py-14 md:py-20"',
        el("div", 'class="max-w-3xl"',
            el("div", 'class="flex items-center gap-3 mb-5"',
                el("span", 'class="bg-red-600 text-white text-xs font-extrabold uppercase tracking-wider px-3 py-1 rounded"', une.get("badge", "À LA UNE")) +
                el("span", 'class="text-xs font-medium text-slate-400"', f"Mise à jour quotidienne • {aujourdhui}")
            ) +
            el("h1", 'class="text-3xl md:text-5xl font-black leading-tight tracking-tight"', une.get("titre", "")) +
            el("p", 'class="mt-5 text-slate-300 text-base md:text-xl leading-relaxed"', une.get("resume", "")) +
            el("div", 'class="mt-8 flex flex-wrap items-center gap-4"',
                el("button", 'onclick="openArticle(\'une\')" class="bg-red-600 hover:bg-red-700 text-white font-bold px-6 py-3.5 rounded-lg shadow-lg transition"', "Lire le dossier complet →")
            )
        )
    )
)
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

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
)

raw_text = response.text.replace("```json", "").replace("```", "").strip()
data = json.loads(raw_text)

une = data.get("une", {})
articles = data.get("articles", [])

tw_cdn = "https://" + "https://tailwindcss.com"

articles_dict = {
    "une": {
        "titre": une.get("titre", "À la une des parcs mondiaux"),
        "categorie": une.get("badge", "À LA UNE"),
        "parc": une.get("parc", "Monde"),
        "contenu": une.get("contenu_complet", "").replace("\n\n", el("br", self_closing=True) * 2)
    }
}

couleurs_cat = {
    "FRANCE": ("border-red-600", "bg-red-50 text-red-700"),
    "EUROPE": ("border-blue-600", "bg-blue-50 text-blue-700"),
    "ÉTATS-UNIS": ("border-indigo-600", "bg-indigo-50 text-indigo-700"),
    "ASIE": ("border-emerald-600", "bg-emerald-50 text-emerald-700")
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

    border_col, badge_col = couleurs_cat.get(cat_nom, ("border-slate-800", "bg-slate-100 text-slate-700"))

    articles_dict[aid] = {
        "titre": titre_art,
        "categorie": f"{cat_nom} • {pays_nom}",
        "parc": parc_nom,
        "contenu": contenu_art.replace("\n\n", el("br", self_closing=True) * 2)
    }

    header_card = el("div", 'class="flex items-center justify-between gap-2 mb-3"',
        el("span", f'class="{badge_col} text-[11px] font-extrabold uppercase tracking-wider px-2.5 py-1 rounded-md"', cat_nom) +
        el("span", 'class="text-xs font-medium text-slate-400"', pays_nom)
    )

    body_top = el("div", "",
        header_card +
        el("div", 'class="text-xs font-bold text-slate-500 uppercase tracking-wide mb-1"', parc_nom) +
        el("h3", 'class="text-lg font-extrabold text-slate-900 leading-snug group-hover:text-red-600 transition"', titre_art) +
        el("p", 'class="mt-3 text-sm text-slate-600 leading-relaxed"', resume_art)
    )

    body_bot = el("div", 'class="mt-6 pt-4 border-t border-slate-100 flex items-center justify-between"',
        el("span", 'class="text-xs text-slate-400"', f"Édition du {aujourdhui}") +
        el("button", f'onclick="openArticle(\'{aid}\')" class="text-sm font-bold text-red-600 hover:text-red-700"', "Lire l'article →")
    )

    cards_html += el("article", f'data-cat="{cat_nom}" class="article-card group bg-white rounded-xl p-6 shadow-sm hover:shadow-lg transition duration-300 border border-slate-200/80 border-t-4 {border_col} flex flex-col justify-between"',
        body_top + body_bot
    )

nav_html = el("nav", 'class="sticky top-0 z-40 bg-white/95 backdrop-blur border-b border-slate-200"',
    el("div", 'class="max-w-7xl mx-auto px-4 h-20 flex items-center justify-between"',
        el("a", 'href="#" onclick="filterCat(\'ALL\')" class="flex items-center gap-3"',
            el("div", 'class="w-10 h-10 rounded-lg bg-red-600 flex items-center justify-center text-white font-black text-xl shadow-sm"', "🎢") +
            el("div", "",
                el("span", 'class="text-2xl font-black tracking-tight text-slate-900"', "Parcs " + el("span", 'class="text-red-600"', "Monde")) +
                el("span", 'class="block text-[10px] font-bold tracking-widest text-slate-400 uppercase -mt-1"', "Le quotidien des parcs d'attractions")
            )
        ) +
        el("div", 'class="hidden md:flex items-center gap-6 text-xs font-bold tracking-wider uppercase text-slate-600"',
            el("button", 'onclick="filterCat(\'ALL\')" class="hover:text-red-600 transition"', "Tout") +
            el("button", 'onclick="filterCat(\'FRANCE\')" class="hover:text-red-600 transition"', "France") +
            el("button", 'onclick="filterCat(\'EUROPE\')" class="hover:text-red-600 transition"', "Europe") +
            el("button", 'onclick="filterCat(\'ÉTATS-UNIS\')" class="hover:text-red-600 transition"', "États-Unis") +
            el("button", 'onclick="filterCat(\'ASIE\')" class="hover:text-red-600 transition"', "Asie")
        ) +
        el("input", 'type="text" id="searchBox" onkeyup="searchArticles()" placeholder="Rechercher un parc..." class="w-40 sm:w-56 px-4 py-2 text-xs bg-slate-100 border border-slate-200 rounded-full focus:outline-none focus:ring-2 focus:ring-red-500"', self_closing=True)
    )
)

hero_html = el("section", 'class="bg-slate-900 text-white border-b-4 border-red-600"',
    el("div", 'class="max-w-7xl mx-auto px-4 py-14 md:py-20"',
        el("div", 'class="max-w-3xl"',
            el("div", 'class="flex items-center gap-3 mb-5"',
                el("span", 'class="bg-red-600 text-white text-xs font-extrabold uppercase tracking-wider px-3 py-1 rounded"', une.get("badge", "À LA UNE")) +
                el("span", 'class="text-xs font-medium text-slate-400"', f"Mise à jour quotidienne • {aujourdhui}")
            ) +
            el("h1", 'class="text-3xl md:text-5xl font-black leading-tight tracking-tight"', une.get("titre", "")) +
            el("p", 'class="mt-5 text-slate-300 text-base md:text-xl leading-relaxed"', une.get("resume", "")) +
            el("div", 'class="mt-8 flex flex-wrap items-center gap-4"',
                el("button", 'onclick="openArticle(\'une\')" class="bg-red-600 hover:bg-red-700 text-white font-bold px-6 py-3.5 rounded-lg shadow-lg transition"', "Lire le dossier complet →")
            )
        )
    )
)
main_html = el("main", 'class="max-w-7xl mx-auto px-4 py-12"',
    el("div", 'class="flex items-end justify-between border-b border-slate-200 pb-4 mb-8"',
        el("div", "",
            el("span", 'class="text-xs font-bold text-red-600 uppercase tracking-widest"', "Tour d'horizon mondial") +
            el("h2", 'class="text-2xl md:text-3xl font-black text-slate-900 mt-1"', "Les dernières infos des grands parcs")
        ) +
        el("span", 'class="text-xs text-slate-500 hidden sm:inline"', f"Édition du {aujourdhui}")
    ) +
    el("div", 'id="grid" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6"', cards_html)
)

modal_html = el("div", 'id="articleModal" class="hidden fixed inset-0 z-50 bg-slate-950/75 backdrop-blur-sm flex items-center justify-center p-4"',
    el("div", 'class="bg-white rounded-2xl max-w-2xl w-full max-h-[90vh] overflow-y-auto shadow-2xl border-t-8 border-red-600"',
        el("div", 'class="p-6 md:p-10"',
            el("div", 'class="flex items-center justify-between gap-4 mb-4"',
                el("div", 'class="flex items-center gap-2"',
                    el("span", 'id="modalCat" class="bg-red-50 text-red-700 text-xs font-extrabold uppercase px-3 py-1 rounded-md"', "") +
                    el("span", 'id="modalParc" class="text-xs font-bold text-slate-500 uppercase tracking-wider"', "")
                ) +
                el("button", 'onclick="closeArticle()" class="w-9 h-9 rounded-full bg-slate-100 hover:bg-red-600 hover:text-white text-slate-600 font-bold transition"', "✕")
            ) +
            el("h2", 'id="modalTitle" class="text-2xl md:text-3xl font-black text-slate-900 leading-tight"', "") +
            el("div", 'id="modalBody" class="mt-6 text-slate-700 leading-relaxed space-y-4 text-base border-t border-slate-100 pt-6"', "") +
            el("div", 'class="mt-8 pt-4 border-t border-slate-100 flex justify-between items-center"',
                el("span", 'class="text-xs text-slate-400"', f"Parcs Monde • Édition du {aujourdhui}") +
                el("button", 'onclick="closeArticle()" class="bg-slate-900 text-white text-sm font-bold px-5 py-2.5 rounded-lg hover:bg-red-600 transition"', "Fermer l'article")
            )
        )
    )
)

footer_html = el("footer", 'class="bg-slate-950 text-slate-400 py-12 px-4 text-center text-sm mt-12"',
    el("div", 'class="text-white font-black text-xl mb-2"', "🎢 Parcs " + el("span", 'class="text-red-500"', "Monde")) +
    el("p", "", f"Webzine éditorial généré et mis à jour automatiquement chaque jour ({aujourdhui}).")
)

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
    el("script", f'src="{tw_cdn}"', "")
)

body_html = el("body", 'class="bg-slate-50 text-slate-900 font-sans antialiased"',
    nav_html + hero_html + main_html + modal_html + footer_html + el("script", "", js_code)
)

full_doc = el("!DOCTYPE html", "", "", self_closing=True) + "\n" + el("html", 'lang="fr"', head_html + body_html)

with open("index.html", "w", encoding="utf-8") as f:
    f.write(full_doc)
