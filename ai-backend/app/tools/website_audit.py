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
        h1_text = [heading.get_text(" ", strip=True) for heading in soup.find_all("h1")]
        cta_pattern = re.compile(
            r"\b(contact|enquir(?:y|ies)|inquir(?:y|ies)|book|call|buy|start|quote|demo|sign up|get started|learn more|join)\b",
            re.I,
        )
        cta_labels = []
        for element in soup.find_all(["a", "button", "input"]):
            label = " ".join(
                value
                for value in [
                    element.get_text(" ", strip=True),
                    element.get("aria-label", ""),
                    element.get("title", ""),
                    element.get("value", ""),
                ]
                if value
            )
            if cta_pattern.search(label):
                cta_labels.append(label)
        cta_count = len(cta_labels)

        canonical_tag = soup.find("link", rel=lambda value: value and "canonical" in value)
        canonical_url = canonical_tag.get("href", "").strip() if canonical_tag else ""
        viewport_tag = soup.find("meta", attrs={"name": re.compile("^viewport$", re.I)})
        og_title_tag = soup.find("meta", property="og:title")
        og_description_tag = soup.find("meta", property="og:description")
        images = soup.find_all("img")
        images_missing_alt = sum(1 for image in images if not image.get("alt", "").strip())

        gaps: list[dict[str, str]] = []

        def add_gap(issue: str, evidence: str, impact: str, service: str, fix: str) -> None:
            gaps.append({"issue": issue, "evidence": evidence, "impact": impact, "service": service, "fix": fix})

        if not title:
            add_gap("Page title is missing", "No <title> was found in the returned HTML.", "Search results and browser tabs may not clearly identify the page.", "Search Engine Optimisation", "Write a distinct title that states the page offer and brand.")
        elif len(title) < 30 or len(title) > 60:
            add_gap("Page title may need tuning", f"The title is {len(title)} characters; a common target is about 30–60 characters.", "Search snippets may truncate the title or leave the page topic unclear.", "Search Engine Optimisation", "Rewrite the title around the page's primary service and audience.")
        if not description:
            add_gap("Meta description is missing", "No meta description was found in the returned HTML.", "The search snippet may not explain why someone should visit.", "Search Engine Optimisation", "Add a unique description that summarizes the offer and next step.")
        elif len(description) < 120 or len(description) > 160:
            add_gap("Meta description may need tuning", f"The description is {len(description)} characters; a common target is about 120–160 characters.", "The search snippet may be too brief or may be cut off.", "Search Engine Optimisation", "Edit it to summarize the offer, audience, and value in a concise sentence.")
        if h1_count == 0:
            add_gap("Main page heading is missing", "No H1 was found in the returned HTML.", "Visitors and search engines may have a harder time identifying the page's main offer.", "Website Design", "Add one clear H1 that states who the page helps and what it offers.")
        elif h1_count > 1:
            add_gap("Page has multiple H1 headings", f"Found {h1_count} H1 headings: {'; '.join(h1_text[:3])}.", "The page may not have one clear primary topic.", "Website Design", "Keep one primary H1 and use H2/H3 headings for supporting sections.")
        if cta_count < 2:
            add_gap("Few clear calls to action were detected", f"Found {cta_count} CTA-like labels on links, buttons, or inputs in the returned HTML.", "Visitors may not see an obvious next step from the initial page content.", "Website Design", "Add clear, repeated actions such as booking a consultation or requesting a quote.")
        if h2_count < 2:
            add_gap("Few supporting sections were detected", f"Found {h2_count} H2 headings in the returned HTML.", "The page may need clearer sections for services, proof, and next steps.", "Website Design", "Organize the page into distinct sections with descriptive headings.")
        if not canonical_url:
            add_gap("Canonical URL is missing", "No canonical link was found in the returned HTML.", "Search engines may have less guidance when the same page is reachable through multiple URLs.", "Search Engine Optimisation", "Add a canonical URL for the preferred version of this page.")
        if not viewport_tag:
            add_gap("Mobile viewport metadata is missing", "No viewport meta tag was found in the returned HTML.", "Mobile browsers may not render the page at the intended device width.", "Website Design", "Add and verify a responsive viewport configuration.")
        if not og_title_tag or not og_description_tag:
            missing_social_fields = ", ".join(
                field
                for field, present in [("og:title", bool(og_title_tag)), ("og:description", bool(og_description_tag))]
                if not present
            )
            add_gap("Social sharing metadata is incomplete", f"Missing {missing_social_fields} in the returned HTML.", "Shared links may show incomplete or generic previews on social and messaging platforms.", "Search Engine Optimisation", "Add Open Graph title and description tags that match this page's offer.")
        if images and images_missing_alt:
            add_gap("Some images lack alt text", f"{images_missing_alt} of {len(images)} image elements have no non-empty alt text in the returned HTML.", "Screen reader users may miss image meaning, and search engines receive less image context.", "Website Design", "Add concise descriptive alt text to meaningful images and keep decorative images empty by design.")

        pain_points = [gap["issue"] for gap in gaps]
        if not pain_points:
            pain_points = ["No gaps were detected in the limited title, description, headings, CTA labels, canonical, viewport, and image-alt checks."]

        return {
            "url": str(response.url),
            "title": title,
            "description": description,
            "h1Count": h1_count,
            "h1Text": h1_text[:3],
            "h2Count": h2_count,
            "ctaCount": cta_count,
            "ctaLabels": cta_labels[:8],
            "canonicalUrl": canonical_url,
            "hasViewport": bool(viewport_tag),
            "imageCount": len(images),
            "imagesMissingAlt": images_missing_alt,
            "hasOpenGraphTitle": bool(og_title_tag),
            "hasOpenGraphDescription": bool(og_description_tag),
            "gaps": gaps,
            "painPoints": pain_points,
        }
    except Exception:
        return None
