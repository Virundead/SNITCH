import requests
from bs4 import BeautifulSoup
from requests import Response

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
    )
}

SPAM_WORDS = [
    "spam",
    "estafa",
    "fraude",
    "acoso",
    "molesto",
    "publicidad",
    "agresiva",
    "scam",
    "robo",
]

SAFE_WORDS = [
    "seguro",
    "confiable",
    "empresa legitima",
    "no molesta",
    "sin riesgo",
    "fiable",
]


def _safe_get(url: str) -> Response | None:
    try:
        return requests.get(url, timeout=12, headers=HEADERS)
    except Exception:
        return None


def _score_from_text(text: str):
    content = (text or "").lower()
    if not content:
        return 0, False

    positive = sum(1 for word in SPAM_WORDS if word in content)
    negative = sum(1 for word in SAFE_WORDS if word in content)

    # Weighted heuristic: more spam terms pushes score up, safe terms lowers it.
    raw_score = 5 + (positive * 2) - negative
    score = max(0, min(10, raw_score))
    spam = score >= 7

    if "no hay informacion" in content or "sin comentarios" in content:
        return 0, False

    return score, spam


def _build_result(source: str, score: int, spam: bool):
    return {
        "source": source,
        "spam": spam,
        "score": score,
    }


def check_tellows(number: str):
    url = f"https://www.tellows.es/num/{number}"

    try:
        response = requests.get(url, timeout=12, headers=HEADERS)
        soup = BeautifulSoup(response.text, "html.parser")

        score_tag = soup.find("div", class_="score")

        if score_tag:
            score = int(score_tag.text.strip())
            spam = score >= 7
        else:
            score = 0
            spam = False

        return {
            "source": "tellows",
            "spam": spam,
            "score": score
        }

    except Exception as e:
        return {
            "source": "tellows",
            "spam": False,
            "score": 0
        }


def check_listaspam(number: str):
    url = f"https://www.listaspam.com/busca.php?Telefono={number}"
    response = _safe_get(url)
    if not response:
        return _build_result("listaspam", 0, False)

    soup = BeautifulSoup(response.text, "html.parser")
    score, spam = _score_from_text(soup.get_text(" ", strip=True))
    return _build_result("listaspam", score, spam)


def check_responderono(number: str):
    url = f"https://www.responderono.es/numero-de-telefono/{number}"
    response = _safe_get(url)
    if not response:
        return _build_result("responderono", 0, False)

    soup = BeautifulSoup(response.text, "html.parser")
    score, spam = _score_from_text(soup.get_text(" ", strip=True))
    return _build_result("responderono", score, spam)


def check_teledigo(number: str):
    url = f"https://www.teledigo.com/telefono/{number}"
    response = _safe_get(url)
    if not response:
        return _build_result("teledigo", 0, False)

    soup = BeautifulSoup(response.text, "html.parser")
    score, spam = _score_from_text(soup.get_text(" ", strip=True))
    return _build_result("teledigo", score, spam)


def check_all_sources(number: str):
    return [
        check_tellows(number),
        check_listaspam(number),
        check_responderono(number),
        check_teledigo(number),
    ]