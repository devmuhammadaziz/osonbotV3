KELISHAMIZ_NARX = "Нархини келишамиз"


def format_narxi_line(data: dict, emoji: str) -> str:
    """Build the price caption line. Negotiable listings skip the number."""
    narxi = str(data.get("narxi") or "")
    valyuta = str(data.get("valyuta") or "")
    if narxi == KELISHAMIZ_NARX or valyuta.strip() == KELISHAMIZ_NARX:
        return f"{emoji} {KELISHAMIZ_NARX}\n\n"
    return f"{emoji} Нархи: {narxi}{valyuta}\n\n"
