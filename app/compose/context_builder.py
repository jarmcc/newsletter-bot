from datetime import datetime
from typing import Any

from models import Article

def generate_context(title: str, summary: str, articles: list[Article]) -> dict[str, Any]:
    return {
        "title": title,
        "date": datetime.now().strftime("%B %d, %Y"),
        "summary": summary,
        "article_rows": [article.to_dict() for article in articles]
    }