import re

import httpx
from bs4 import BeautifulSoup


def extract_website_url(message: str) -> str | None:
    match = re.search(r"https?://[^\s]+|(?:[a-z0-9-]+\.)+[a-z]{2,}(?:/[^\s]*)?", message, re.IGNORECASE)
    return match.group(0) if match else None


async def audit_website(url: str) -> dict | None:
    try:
        normalized = url if url.startswith(("http://", "https://")) else f"https://{url}"
        headers = {"User-Agent": "AR-Digitals-AI-Audit/1.0"}
        async with httpx.AsyncClient(timeout=8, follow_redirects=True, headers=headers) as client:
            response = await client.get(normalized)
        if response.status_code >= 400:
            return None

        soup = BeautifulSoup(response.text[:180000], "html.parser")
        title = soup.title.get_text(" ", strip=True) if soup.title else ""
        title = re.sub(
            r"\b(?:[A-Za-z]\s+){2,}[A-Za-z]\b",
            lambda match: re.sub(r"\s+", "", match.group(0)),
            title,
        )
        description_tag = soup.find("meta", attrs={"name": re.compile("^description$", re.I)})
        description = description_tag.get("content", "").strip() if description_tag else ""
        h1_count = len(soup.find_all("h1"))
        h2_count = len(soup.find_all("h2"))
        text = soup.get_text(" ", strip=True).lower()
        cta_count = sum(text.count(word) for word in ["contact", "enquiry", "inquiry", "book", "call", "buy", "start", "quote", "demo"])

        pain_points = [
            "Missing page title, which weakens SEO and sharing clarity." if not title else "",
            "Missing meta description, so search snippets may be weak." if not description else "",
            "No H1 heading was found in the page HTML, so the main offer may be unclear to search engines." if h1_count == 0 else "",
            "Multiple H1 tags found; the page may need cleaner hierarchy." if h1_count > 1 else "",
            "Few call-to-action signals found; visitors may not know the next step." if cta_count < 3 else "",
            "Low section structure; the page may need clearer service/proof sections." if h2_count < 2 else "",
        ]
        pain_points = [point for point in pain_points if point]

        return {
            "url": str(response.url),
            "title": title,
            "description": description,
            "h1Count": h1_count,
            "h2Count": h2_count,
            "ctaCount": cta_count,
            "painPoints": pain_points or ["No major surface-level issue found in the quick scan."],
        }
    except Exception:
        return None
