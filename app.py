
import streamlit as st
import requests
import re
from bs4 import BeautifulSoup
from datetime import datetime

st.set_page_config(
    page_title="PokéSniper AI",
    page_icon="⚡",
    layout="centered"
)

st.title("⚡ PokéSniper AI")
st.subheader("Surveillance des stocks Pokémon")

st.info(
    "Assistant de veille Pokémon. "
    "Aucun achat ne sera effectué automatiquement."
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
    "Les vendeurs Marketplace doivent être exclus."
)

urls = st.text_area(
    "Colle ici les liens des pages produits "
    "(un lien par ligne)",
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

            st.write("🔍 Vérification :", url)

            try:
                response = requests.get(
                    url,
                    headers={
                        "User-Agent": "Mozilla/5.0"
                    },
                    timeout=15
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

                found = [
                    word for word in search_words
                    if word in page_text
                ]

                # Détection simple d'un prix en euros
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
                        "Aucun prix en euros repéré sur cette page."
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

                st.success("Page accessible")

                if found:
                    st.write(
                        "Mots-clés trouvés : "
                        + ", ".join(found)
                    )
                else:
                    st.warning("Aucun mot-clé trouvé.")

                if stock_found:
                    st.write("📦 Indications de disponibilité :")
                    st.write(", ".join(stock_found))
                else:
                    st.warning(
                        "Aucune indication de stock détectée."
                    )

                st.caption(
                    "Vérifié le "
                    + datetime.now().strftime(
                        "%d/%m/%Y à %H:%M:%S"
                    )
                )

                st.link_button(
                    "Voir le produit",
                    url
                )

            except Exception as error:
                st.error(
                    "Impossible de vérifier cette page : "
                    + str(error)
                )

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
        st.error(f"Erreur : {error}")

st.divider()
st.subheader("🔎 Analyse des disponibilités")

st.info(
    "La détection dépend des informations "
    "que chaque magasin affiche sur sa page."
)

st.caption(
    "Les résultats doivent être vérifiés "
    "sur le site du vendeur avant tout achat."
)
