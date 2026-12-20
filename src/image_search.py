"""Recherche d'images fixes géolocalisées sur Wikimedia Commons."""

from __future__ import annotations

import json
import re
import unicodedata
from html import unescape
from urllib.parse import urlencode
from urllib.request import Request, urlopen


# Villes et destinations repérées dans les PDF du corpus.
PLACES = {
    "Yasmine Hammamet": (36.374, 10.538, ("yasmine hammamet",)),
    "Port El Kantaoui": (35.8958, 10.5943, ("port el kantaoui", "el kantaoui", "kantaoui")),
    "El Haouaria": (37.0511, 11.0147, ("el haouaria", "haouaria")),
    "Sidi Bou Said": (36.8709, 10.3417, ("sidi bou said", "sidi bou said")),
    "Hammamet": (36.400, 10.617, ("hammamet",)),
    "Nabeul": (36.451, 10.736, ("nabeul",)),
    "Sousse": (35.825, 10.640, ("sousse",)),
    "Tunis": (36.807, 10.182, ("tunis",)),
    "Tunisie": (36.800, 10.180, ("tunisie",)),
    "Sfax": (34.741, 10.760, ("sfax",)),
    "Djerba": (33.875, 10.858, ("djerba", "houmt souk")),
    "Monastir": (35.764, 10.811, ("monastir",)),
    "Kairouan": (35.678, 10.096, ("kairouan",)),
    "Bizerte": (37.274, 9.874, ("bizerte",)),
    "Gafsa": (34.425, 8.784, ("gafsa",)),
    "Carthage": (36.853, 10.323, ("carthage", "carthago")),
    "La Marsa": (36.878, 10.325, ("la marsa",)),
    "Beja": (36.726, 9.182, ("beja", "beja")),
    "El Jem": (35.296, 10.707, ("el jem", "el djem")),
    "Jendouba": (36.501, 8.780, ("jendouba",)),
    "Kasserine": (35.168, 8.837, ("kasserine",)),
    "Menzel Temime": (36.784, 10.989, ("menzel temime",)),
    "Cap Bon": (36.451, 10.736, ("cap bon",)),
}


def _plain_text(value: str) -> str:
    """Retire les balises HTML des métadonnées Commons."""
    return unescape(re.sub(r"<[^>]+>", "", value or "")).strip()


def _normalize(value: str) -> str:
    value = unicodedata.normalize("NFKD", value.casefold())
    return "".join(char for char in value if not unicodedata.combining(char))


def _find_place(text: str) -> tuple[str, tuple[float, float, tuple[str, ...]]] | None:
    """Trouve la destination mentionnée le plus récemment, avec limites de mots."""
    normalized = _normalize(text)
    candidates = []
    for label, details in PLACES.items():
        for alias in details[2]:
            match = re.search(r"(?<!\w)" + re.escape(_normalize(alias)) + r"(?!\w)", normalized)
            if match:
                candidates.append((match.end(), label, details))
    if not candidates:
        return None
    _, label, details = max(candidates, key=lambda item: (item[0], len(item[2][2][0])))
    return label, details


def find_destination_image(text: str) -> dict | None:
    """Retourne une image Commons correspondant à une destination mentionnée."""
    match = _find_place(text)
    if match is None:
        return None
    destination, (latitude, longitude, _) = match

    params = {
        "action": "query",
        "generator": "geosearch",
        "ggscoord": f"{latitude}|{longitude}",
        "ggsradius": 10000,
        "ggsnamespace": 6,
        "ggslimit": 50,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata|size",
        "iiurlwidth": 1200,
        "format": "json",
    }
    request = Request(
        "https://commons.wikimedia.org/w/api.php?" + urlencode(params),
        headers={"User-Agent": "TunisiaTravelAssistant/1.0 (Wikimedia Commons image lookup)"},
    )

    try:
        with urlopen(request, timeout=8) as response:
            payload = json.load(response)
    except Exception:
        return None

    tourist_terms = (
        "medina", "beach", "plage", "coast", "coastal", "sea", "seafront",
        "harbor", "port", "marina", "kasbah", "ribat", "mosque", "mosquee",
        "museum", "musee", "fort", "rampart", "rempart", "monument", "ruins",
        "ruine", "archaeological", "archeologique", "amphitheatre", "amphitheater",
        "panorama", "view", "vue", "landscape", "paysage", "oasis", "island", "ile",
        "architecture", "old town", "skyline", "gate", "porte", "palace", "palais",
        "waterfront", "souks", "souk", "sunset", "sunrise", "lagoon", "lagune",
    )
    exclude_terms = (
        "portrait", "selfie", "shopkeeper", "storekeeper", "restaurant", "menu",
        "meal", "food", "dish", "vehicle", "taxi", "bus", "train", "car park",
        "airport", "interior", "person", "people", "family", "wedding",
    )
    ranked = []
    pages = payload.get("query", {}).get("pages", {}).values()
    for page in pages:
        info_list = page.get("imageinfo") or []
        if not info_list:
            continue
        info = info_list[0]
        title = page.get("title", "Image Wikimedia Commons").removeprefix("File:")
        normalized_title = _normalize(title)
        if any(term in normalized_title for term in exclude_terms):
            continue
        # Keep landscape or architectural photos with enough resolution for the interface.
        if info.get("width", 0) < 800 or info.get("height", 0) < 500:
            continue
        score = sum(2 if term in normalized_title else 0 for term in tourist_terms)
        if destination.casefold() in normalized_title.casefold():
            score += 1
        if score < 2:
            continue
        metadata = info.get("extmetadata", {})
        image_url = info.get("thumburl") or info.get("url")
        page_url = info.get("descriptionurl")
        if not image_url or not page_url:
            continue
        ranked.append((score, {
            "url": image_url,
            "page_url": page_url,
            "title": title,
            "author": _plain_text(metadata.get("Artist", {}).get("value", "Auteur non indique")),
            "license": _plain_text(metadata.get("LicenseShortName", {}).get("value", "Licence indiquee sur Commons")),
            "destination": destination,
        }))
    if not ranked:
        return None
    ranked.sort(key=lambda item: item[0], reverse=True)
    return ranked[0][1]
