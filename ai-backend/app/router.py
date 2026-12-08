from app.schemas import AgentIntent


AGENT_NAMES: dict[AgentIntent, str] = {
    "website_faq": "Website Information Agent",
    "services_advisor": "Services Advisor Agent",
    "portfolio_match": "Portfolio Matching Agent",
    "career": "Career Agent",
    "resume_review": "Resume Scanner Agent",
    "website_audit": "Website Audit Agent",
    "campaign_planner": "Campaign Planner Agent",
    "email_draft": "Email Drafting Agent",
}


def has_any(text: str, words: list[str]) -> bool:
    return any(word in text for word in words)


def classify_intent(message: str, resume_text: str | None = None, website_url: str | None = None) -> AgentIntent:
    text = message.lower()

    if resume_text or has_any(text, ["resume", "cv", "fit for", "eligible", "candidate"]):
        return "resume_review"
    if website_url or has_any(text, ["scan my website", "audit", "analyze my website", "analyse my website", "website link", "pain point"]):
        return "website_audit"
    if has_any(text, ["campaign", "ad copy", "ads plan", "content calendar", "planner", "marketing plan"]):
        return "campaign_planner"
    if has_any(text, ["mail", "email", "draft", "write to", "inquiry"]):
        return "email_draft"
    if has_any(text, ["career", "job", "internship", "apply", "opening", "hiring"]):
        return "career"
    if has_any(text, ["portfolio", "work", "case study", "testimonial", "example", "client"]):
        return "portfolio_match"
    if has_any(text, ["service", "need", "help my business", "branding", "seo", "social media", "google ads", "website", "marketing"]):
        return "services_advisor"

    return "website_faq"
