import os
import datetime
import urllib.request
import json

api_key = os.environ["GEMINI_API_KEY"]
aujourdhui = datetime.datetime.now().strftime("%d/%m/%Y")

parcs = ["Disneyland Paris", "Parc Astérix", "Futuroscope", "Puy du Fou"]

prompt = f"""
Nous sommes le {aujourdhui}. Agis comme un guide expert des parcs d'attractions en France.
Pour chacun de ces parcs : {', '.join(parcs)}, rédige une fiche pratique et claire pour aujourd'hui.
Inclus pour chaque parc :
1. Statut saisonnier habituel à cette période de l'année (ouvert, saison Noël/hiver, fermeture annuelle, etc.) et horaires typiques.
2. Les nouveautés ou événements majeurs du moment.
3. Un conseil malin pour éviter l'attente.

Génère UNIQUEMENT du code HTML propre (sans balises ```html) représentant des cartes modernes avec Tailwind CSS (bg-white p-6 rounded-xl shadow) pour intégrer directement dans le <body> d'une page web. Utilise des titres <h2> pour chaque parc, des emojis, et un ton accueillant.
"""

base_url = "https://googleapis.com"
endpoint = "/v1beta/models/gemini-2.5-flash:generateContent?key="
url = base_url + endpoint + api_key

data = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})

with urllib.request.urlopen(req) as response:
    result = json.loads(response.read().decode("utf-8"))
    contenu_ia = result["candidates"][0]["content"]["parts"][0]["text"]

tailwind_script = "https://cdn." + "tailwindcss.com"

html_complet = f"""<!DOCTYPE html>
<html lang="fr">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Guide des Parcs en France - Infos & Horaires du {aujourdhui}</title>
    <meta name="description" content="Toutes les informations à jour du {aujourdhui} sur Disneyland Paris, Parc Astérix, Futuroscope et Puy du Fou : ouverture, nouveautés et conseils.">
    <script src="{tailwind_script}"></script>
</head>
<body class="bg-slate-100 text-slate-800 font-sans">
    <header class="bg-blue-700 text-white py-8 px-4 text-center shadow-md">
        <h1 class="text-3xl md:text-4xl font-bold">🎢 Guide Quotidien des Parcs</h1>
        <p class="mt-2 text-blue-100">Mise à jour automatique par IA le {aujourdhui}</p>
    </header>
    <main class="max-w-4xl mx-auto p-6 space-y-6">
        {contenu_ia}
    </main>
    <footer class="text-center text-sm text-slate-500 py-8">
        Informations générées automatiquement chaque matin • Vérifiez toujours les horaires officiels avant votre départ.
    </footer>
</body>
</html>
"""

with open("index.html", "w", encoding="utf-8") as f:
    f.write(html_complet)
