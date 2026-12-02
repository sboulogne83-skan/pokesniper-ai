
import os
import re
import requests
from bs4 import BeautifulSoup
from datetime import datetime

# Les adresses seront ajoutées dans les paramètres GitHub
urls = [
    url.strip()
    for url in os.getenv("POKESNIPER_URLS", "").splitlines()
    if url.strip()
]

# Le sujet ntfy sera configuré dans les secrets GitHub
ntfy_topic = os.getenv("NTFY_TOPIC", "").strip()

headers = {
    "User-Agent": "Mozilla/5.0 (compatible; PokeSniperAI/1.0)",
    "Accept-Language": "fr-FR,fr;q=0.9"
}

def notify(message):
    if not ntfy_topic:
        print("Notification non configurée.")
        return

    try:
        response = requests.post(
            "https://ntfy.sh/" + ntfy_topic,
            data=message.encode("utf-8"),
            headers={"Title": "PokéSniper AI ⚡"},
            timeout=15
        )
        response.raise_for_status()
        print("Notification envoyée.")

    except requests.RequestException as error:
        print("Erreur de notification :", error)

def check_page(url):
    print("Vérification :", url)

    try:
        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        text = soup.get_text(" ", strip=True).lower()

        prices = re.findall(
            r"\b\d{1,4}(?:[.,]\d{2})?\s?€",
            text
        )

        unavailable_words = [
            "épuisé",
            "indisponible",
            "rupture de stock"
        ]

        available_words = [
            "ajouter au panier",
            "en stock",
            "disponible"
        ]

        unavailable = any(word in text for word in unavailable_words)
        available = any(word in text for word in available_words)

        print("Prix repéré :", prices[0] if prices else "Non trouvé")

        if available and not unavailable:
            notify(
                "Disponibilité possible détectée !\n"
                + url
                + "\nVérifie le vendeur et le stock sur le site."
            )
            print("Indication de disponibilité détectée.")

        else:
            print("Aucune disponibilité confirmée.")

    except requests.RequestException as error:
        print("Page impossible à lire :", error)

if not urls:
    print("Aucune URL configurée dans POKESNIPER_URLS.")

if not ntfy_topic:
    print("Le secret NTFY_TOPIC n'est pas encore configuré.")

for url in urls:
    check_page(url)

print("Fin de la vérification :", datetime.now().isoformat())
