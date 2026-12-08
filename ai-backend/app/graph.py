from typing import Literal, TypedDict

from langgraph.graph import END, START, StateGraph

from app.actions import actions_for_intent
from app.agents import local_agent_response
from app.llm.gemini import generate_with_gemini
from app.prompts import build_agent_prompt
from app.retrieval import retrieve_relevant_chunks
from app.router import AGENT_NAMES, classify_intent
from app.schemas import AgentIntent, AssistantRequest, AssistantResponse, ChatMessage, KnowledgeChunk
from app.tools.resume_scanner import extract_resume_text
from app.tools.website_audit import audit_website, extract_website_url


class AssistantState(TypedDict, total=False):
    message: str
    history: list[ChatMessage]
    resume_text: str | None
    website_url: str | None
    intent: AgentIntent
    context: list[KnowledgeChunk]
    audit: dict | None
    answer: str
    mode: Literal["gemini", "local"]


def router_node(state: AssistantState) -> AssistantState:
    return {
        "intent": classify_intent(
            state["message"],
            resume_text=state.get("resume_text"),
            website_url=state.get("website_url"),
        )
    }


def retrieve_node(state: AssistantState) -> AssistantState:
    query = f"{state['message']} {state.get('intent', '')}"
    return {"context": retrieve_relevant_chunks(query)}


async def website_audit_prepare_node(state: AssistantState) -> AssistantState:
    url = state.get("website_url") or extract_website_url(state["message"])
    return {"website_url": url, "audit": await audit_website(url) if url else None}


async def specialist_node(state: AssistantState) -> AssistantState:
    prompt = build_agent_prompt(
        intent=state.get("intent", "website_faq"),
        message=state["message"],
        context=state.get("context", []),
        resume_text=state.get("resume_text"),
        audit=state.get("audit"),
    )
    gemini_answer = await generate_with_gemini(prompt)
    if gemini_answer:
        return {"answer": gemini_answer, "mode": "gemini"}

    return {
        "answer": local_agent_response(
            intent=state.get("intent", "website_faq"),
            message=state["message"],
            context=state.get("context", []),
            resume_text=state.get("resume_text"),
            audit=state.get("audit"),
        ),
        "mode": "local",
    }


def route_by_intent(state: AssistantState) -> AgentIntent:
    return state.get("intent", "website_faq")


workflow = StateGraph(AssistantState)
workflow.add_node("router", router_node)
workflow.add_node("retrieve", retrieve_node)
workflow.add_node("website_faq", specialist_node)
workflow.add_node("services_advisor", specialist_node)
workflow.add_node("portfolio_match", specialist_node)
workflow.add_node("career", specialist_node)
workflow.add_node("resume_review", specialist_node)
workflow.add_node("website_audit_prepare", website_audit_prepare_node)
workflow.add_node("website_audit", specialist_node)
workflow.add_node("campaign_planner", specialist_node)
workflow.add_node("email_draft", specialist_node)
workflow.add_edge(START, "router")
workflow.add_edge("router", "retrieve")
workflow.add_conditional_edges(
    "retrieve",
    route_by_intent,
    {
        "website_faq": "website_faq",
        "services_advisor": "services_advisor",
        "portfolio_match": "portfolio_match",
        "career": "career",
        "resume_review": "resume_review",
        "website_audit": "website_audit_prepare",
        "campaign_planner": "campaign_planner",
        "email_draft": "email_draft",
    },
)
workflow.add_edge("website_audit_prepare", "website_audit")
for node_name in ["website_faq", "services_advisor", "portfolio_match", "career", "resume_review", "website_audit", "campaign_planner", "email_draft"]:
    workflow.add_edge(node_name, END)

assistant_graph = workflow.compile()


async def run_assistant_graph(request: AssistantRequest) -> AssistantResponse:
    extracted_resume_text = extract_resume_text(request.resumeFileName, request.resumeFileData)
    resume_text = request.resumeText or extracted_resume_text or None

    result = await assistant_graph.ainvoke(
        {
            "message": request.message or "Please review the uploaded resume or website.",
            "history": request.history[-8:],
            "resume_text": resume_text,
            "website_url": request.websiteUrl,
        }
    )
    intent = result.get("intent", "website_faq")
    context = result.get("context", [])

    return AssistantResponse(
        intent=intent,
        agentName=AGENT_NAMES[intent],
        answer=result.get("answer", "I could not prepare an answer right now. Please try again."),
        actions=actions_for_intent(intent, context),
        sources=context[:4],
        mode=result.get("mode", "local"),
    )
