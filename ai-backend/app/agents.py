from app.knowledge import COMPANY_PROFILE
from app.schemas import AgentIntent, KnowledgeChunk
from app.tools.resume_scanner import scan_resume_fit


def local_agent_response(
    *,
    intent: AgentIntent,
    message: str,
    context: list[KnowledgeChunk],
    resume_text: str | None = None,
    audit: dict | None = None,
) -> str:
    top_context = ", ".join(chunk.title for chunk in context[:3])

    if intent == "website_audit":
        if not audit:
            return "Yes, I can do a quick website audit. Share the website link, and I will check basic SEO, CTA clarity, content structure, trust signals, and then suggest which AR Digitals services can help."
        gaps = audit.get("gaps", [])
        if not gaps:
            return f"""I ran a quick automated HTML scan of {audit['url']}.

The checks for page title and description, headings, CTA labels, canonical URL, mobile viewport metadata, and image alt text did not flag a specific gap.

This scan cannot verify visual mobile layout, page speed, accessibility, conversion analytics, or whether visitors use the CTAs. Those need a manual review."""

        findings = "\n".join(
            f"- **{gap['issue']}** Evidence: {gap['evidence']} Why it matters: {gap['impact']}"
            for gap in gaps[:5]
        )
        recommendations = "\n".join(
            f"- **{gap['service']}:** {gap['fix']}"
            for gap in gaps[:5]
        )
        return f"""I ran a quick automated HTML scan of {audit['url']}.

### Gaps found
{findings}

### How AR Digitals can fix them
{recommendations}

This scan reviews HTML signals only. It does not measure visual mobile layout, page speed, accessibility, analytics, or actual conversion performance."""

    if intent == "resume_review":
        result = scan_resume_fit(resume_text or message)
        strengths = "\n".join(f"- {item}" for item in result["strengths"])
        suggestions = "\n".join(f"- {item}" for item in result["suggestions"])
        return f"""Preliminary resume fit estimate: {result["score"]}/100.

Good signs:
{strengths}

Suggestions before applying:
{suggestions}

This is only an AI screening estimate, not the final hiring decision. You can apply from the career page."""

    if intent == "campaign_planner":
        return f"""Here is a starter campaign plan for your query: "{message}".

Campaign direction:
- Goal: generate awareness first, then inquiries.
- Platforms: Instagram for discovery, Google Search for high-intent leads, WhatsApp/contact page for conversion.
- Content: reels, offer creatives, proof/testimonials, before-after brand posts, and service explainers.
- Funnel: attention creative -> landing/contact page -> WhatsApp/call follow-up.

AR Digitals can support this with Social Media Marketing, Google Ads Campaigns, Branding and Graphic Design, Website Design, and SEO."""

    if intent == "email_draft":
        return f"""Subject: Inquiry for Digital Marketing Services

Hello AR Digitals Team,

I am interested in digital marketing support for my business. I would like to understand how AR Digitals can help with branding, social media marketing, website improvement, SEO, and campaign planning.

Please share the next steps and a suitable time for a discussion.

Thank you.

Send it to: {COMPANY_PROFILE["email"]}"""

    if intent == "career":
        return "AR Digitals is currently hiring for Video Editor and Graphic Designer roles. Internship applications are also open for students and freshers interested in design, editing, social media, and branding. You can use the career links below to apply."

    if intent == "portfolio_match":
        return f"""Based on your question, the most relevant AR Digitals portfolio areas are: {top_context or "campaign creatives, reels, logo identity, packaging, and brand proof"}.

You can view the portfolio page for reels, campaign creatives, packaging work, motion graphics, brand identities, and testimonials."""

    if intent == "services_advisor":
        return """For this need, AR Digitals can help through:
- Social Media Marketing for visibility and engagement.
- Google Ads Campaigns for high-intent enquiries.
- Branding and Graphic Design for stronger recall.
- Website and SEO Growth for trust, search visibility, and conversions.

Share your business type, city, and goal, and I can suggest a sharper service mix."""

    return f"""AR Digitals is a creative digital marketing agency offering social media marketing, Google Ads, branding, graphic design, website design, SEO, reputation management, influencer marketing, content, campaigns, and creative production.

You can contact AR Digitals at {COMPANY_PROFILE["email"]}, {" / ".join(COMPANY_PROFILE["phones"])}, or WhatsApp {COMPANY_PROFILE["whatsapp"]}."""
