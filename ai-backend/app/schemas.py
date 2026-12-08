from typing import Literal

from pydantic import BaseModel, Field


AgentIntent = Literal[
    "website_faq",
    "services_advisor",
    "portfolio_match",
    "career",
    "resume_review",
    "website_audit",
    "campaign_planner",
    "email_draft",
]


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class AgentAction(BaseModel):
    label: str
    href: str


class KnowledgeChunk(BaseModel):
    id: str
    title: str
    section: str
    content: str
    tags: list[str]
    href: str | None = None


class AssistantRequest(BaseModel):
    message: str = Field(default="", max_length=4000)
    history: list[ChatMessage] = Field(default_factory=list)
    resumeText: str | None = Field(default=None, max_length=12000)
    resumeFileName: str | None = Field(default=None, max_length=255)
    resumeFileData: str | None = Field(default=None, max_length=5_000_000)
    websiteUrl: str | None = Field(default=None, max_length=500)


class AssistantResponse(BaseModel):
    intent: AgentIntent
    agentName: str
    answer: str
    actions: list[AgentAction]
    sources: list[KnowledgeChunk]
    mode: Literal["gemini", "local"]
