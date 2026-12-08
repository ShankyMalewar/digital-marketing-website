from app.retrieval import format_context
from app.schemas import AgentIntent, KnowledgeChunk


def build_agent_prompt(
    *,
    intent: AgentIntent,
    message: str,
    context: list[KnowledgeChunk],
    resume_text: str | None = None,
    audit: dict | None = None,
) -> str:
    return f"""You are the {intent} inside the AR Digitals multi-agent website assistant.

Rules:
- Answer only for AR Digitals and its digital marketing, portfolio, contact, and career context.
- Use the provided website context as the source of truth.
- Be concise, useful, and action-focused.
- If suggesting services, map user pain points to AR Digitals services.
- If reviewing a resume, give only a preliminary fit estimate, not a final hiring decision.
- Do not invent unavailable pricing, private client numbers, or guaranteed results.

Website context:
{format_context(context)}

Website audit data:
{audit if audit else "No website audit data."}

Resume text:
{resume_text[:6000] if resume_text else "No resume uploaded."}

User message:
{message}
"""
