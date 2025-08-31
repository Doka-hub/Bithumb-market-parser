import re
import json

TOKEN_PATTERN = re.compile(r'\(([A-Za-z0-9._-]+)\)')


def extract_tokens_by_form(text: str) -> list[str]:
    """
    Извлекает токены только по форме (TOKEN).
    Считаем токеном всё, что в круглых скобках и написано латиницей/цифрами/._-.
    Пример:
        "캠프 네트워크(CAMP) 원화 마켓 추가" -> ["CAMP"]
        "휴머니티 프로토콜(H), 만트라(OM)" -> ["H", "OM"]
    """
    return TOKEN_PATTERN.findall(text)


def get_data() -> dict:
    try:
        with open('data.json', 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"tokens": [], "last_page": 1}


def save_tokens(tokens: list[str]):
    data = get_data()
    if data.get("tokens"):
        data["tokens"].extend(tokens)
    else:
        data["tokens"] = tokens
    with open('data.json', 'w') as f:
        json.dump(data, f)


def save_last_page(page: int):
    data = get_data()
    data["last_page"] = page
    with open('data.json', 'w') as f:
        json.dump(data, f)


def load_last_page() -> int:
    data = get_data()
    return data.get("last_page", 1)
