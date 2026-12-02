
import streamlit as st
import requests
import re
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urlparse

st.set_page_config(
    page_title="PokéSniper AI",
    page_icon="⚡",
    layout="centered"
)

st.title("⚡ PokéSniper AI")
st.subheader("Surveillance des stocks Pokémon")

st.info(
    "Assistant de veille Pokémon. "
    "Aucun achat automatique."
)

retailers = [
    "Auchan",
    "Smyths Toys",
    "JouéClub",
    "King Jouet",
    "Fnac",
    "Cultura",
    "Carrefour",
    "E.Leclerc"
]

st.header("🔎 Rechercher un produit")

product = st.text_input(
    "Nom du produit",
    value="Pokémon 30ème anniversaire UPC"
)

keywords = st.text_input(
    "Mots-clés à rechercher",
    value="pokemon, coffret, disponible, stock"
)

st.header("🏬 Pages des magasins")

official_only = st.checkbox(
    "🏬 Uniquement les produits vendus directement par l'enseigne",
    value=True
)

st.caption(
    "Attention : le filtrage réel des vendeurs Marketplace "
    "n'est pas encore programmé."
)

urls = st.text_area(
    "Liens des produits (un par ligne)",
    placeholder="https://..."
)

st.caption("Magasins suivis : " + ", ".join(retailers))

if st.button("🚀 Lancer la vérification", use_container_width=True):

    if not product.strip():
        st.warning("Entre un nom de produit.")

    elif not urls.strip():
        st.warning("Ajoute au moins un lien de produit.")

    else:
        search_words = [
            word.strip().lower()
            for word in keywords.split(",")
            if word.strip()
        ]

        for url in urls.splitlines():
            url = url.strip()

            if not url:
                continue

            st.divider()
            st.write("🔍 Produit :", url)

            st.link_button(
                "🌐 Ouvrir la fiche produit",
                url
            )

            try:
                parsed_url = urlparse(url)

                if parsed_url.scheme not in ("http", "https"):
                    st.error("Adresse web invalide.")
                    continue

                response = requests.get(
                    url,
                    headers={
                        "User-Agent": (
                            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                            "AppleWebKit/537.36 "
                            "(KHTML, like Gecko) "
                            "Chrome/131.0.0.0 Safari/537.36"
                        ),
                        "Accept-Language": "fr-FR,fr;q=0.9"
                    },
                    timeout=20,
                    allow_redirects=True
                )

                response.raise_for_status()

                soup = BeautifulSoup(
                    response.text,
                    "html.parser"
                )

                page_text = soup.get_text(
                    " ",
                    strip=True
                ).lower()

                st.success("Page accessible")

                found = [
                    word for word in search_words
                    if word in page_text
                ]

                price_matches = re.findall(
                    r"\b\d{1,4}(?:[.,]\d{2})?\s?€",
                    page_text
                )

                if price_matches:
                    st.write(
                        "💶 Prix repéré :",
                        price_matches[0]
                    )
                else:
                    st.info(
                        "Aucun prix en euros repéré."
                    )

                stock_words = [
                    "en stock",
                    "disponible",
                    "ajouter au panier",
                    "acheter",
                    "épuisé",
                    "indisponible"
                ]

                stock_found = [
                    word for word in stock_words
                    if word in page_text
                ]

                if found:
                    st.write(
                        "Mots-clés trouvés : "
                        + ", ".join(found)
                    )
                else:
                    st.warning("Aucun mot-clé trouvé.")

                if stock_found:
                    st.write(
                        "📦 Indications de disponibilité :"
                    )
                    st.write(", ".join(stock_found))
                else:
                    st.warning(
                        "Aucune indication de disponibilité détectée."
                    )

                st.caption(
                    "Vérifié le "
                    + datetime.now().strftime(
                        "%d/%m/%Y à %H:%M:%S"
                    )
                )

            except requests.RequestException as error:
                st.warning(
                    "Lecture automatique impossible. "
                    "Le magasin peut bloquer les robots "
                    "ou nécessiter JavaScript."
                )
                st.caption("Détail technique : " + str(error))

            except Exception as error:
                st.warning(
                    "Une erreur est survenue pendant l'analyse."
                )
                st.caption(str(error))

st.divider()

st.subheader("🛒 Validation des achats")

st.warning(
    "PokéSniper AI ne commande rien et "
    "n'effectue aucun paiement. "
    "Tu gardes toujours le contrôle."
)

st.caption("PokéSniper AI — Version prototype")

st.divider()

st.subheader("🔔 Notifications Samsung")

if st.button("Tester ma notification"):
    try:
        response = requests.post(
            "https://ntfy.sh/pokesniper-fr-8mQ4vZ7pK2xN9cR6",
            data="Test PokéSniper AI ! ⚡".encode("utf-8"),
            headers={"Title": "PokéSniper AI"},
            timeout=15
        )

        response.raise_for_status()
        st.success("Notification envoyée !")

    except requests.RequestException as error:
        st.error("Erreur d'envoi : " + str(error))

st.divider()

st.subheader("🔎 Analyse des disponibilités")

st.info(
    "Certains magasins bloquent les lectures automatiques. "
    "Dans ce cas, ouvre la fiche produit avec le bouton prévu."
)

st.caption(
    "Les prix et disponibilités détectés sont indicatifs. "
    "Vérifie toujours les informations sur le site du vendeur."
)
