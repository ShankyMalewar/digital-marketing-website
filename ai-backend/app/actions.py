from app.knowledge import PRIMARY_ACTIONS
from app.schemas import AgentAction, AgentIntent, KnowledgeChunk


BASE_ACTIONS: dict[AgentIntent, list[AgentAction]] = {
    "website_faq": [AgentAction(label="Contact AR Digitals", href="/contact"), AgentAction(label="Explore services", href="/#services")],
    "services_advisor": [AgentAction(label="Explore services", href="/#services"), AgentAction(label="Start a project", href="/contact")],
    "portfolio_match": [AgentAction(label="View portfolio", href="/portfolio"), AgentAction(label="Start a project", href="/contact")],
    "career": [AgentAction(label="Apply for internship", href="/career/apply?type=internship"), AgentAction(label="Apply for jobs", href="/career/apply?type=employment")],
    "resume_review": [AgentAction(label="Apply for internship", href="/career/apply?type=internship"), AgentAction(label="Apply for jobs", href="/career/apply?type=employment")],
    "website_audit": [AgentAction(label="Explore website services", href="/#services"), AgentAction(label="Book a strategy call", href="/contact")],
    "campaign_planner": [AgentAction(label="View campaign work", href="/portfolio"), AgentAction(label="Plan with AR Digitals", href="/contact")],
    "email_draft": [AgentAction(label="Open contact page", href="/contact"), AgentAction(label="Email AR Digitals", href="mailto:ardigitalbranding@gmail.com")],
}


def actions_for_intent(intent: AgentIntent, context: list[KnowledgeChunk]) -> list[AgentAction]:
    contextual = [AgentAction(label=f"Open {chunk.section}", href=chunk.href) for chunk in context if chunk.href]
    merged = [*BASE_ACTIONS[intent], *contextual, *PRIMARY_ACTIONS]
    seen: set[tuple[str, str]] = set()
    actions: list[AgentAction] = []

    for action in merged:
        key = (action.label, action.href)
        if key in seen:
            continue
        seen.add(key)
        actions.append(action)

    return actions[:4]
