"use client";

import { FormEvent, ReactNode, useEffect, useRef, useState } from "react";
import styles from "./AIAssistant.module.css";

type AgentAction = { label: string; href: string };
type ChatMessage = { role: "user" | "assistant"; content: string };
type AssistantResponse = { agentName: string; answer: string; actions: AgentAction[]; mode: "gemini" | "local" };
type ResumeAttachment = { name: string; data: string };
type UiMessage = ChatMessage & { meta?: Pick<AssistantResponse, "agentName" | "actions" | "mode"> };
type AssistantMode = "ask" | "audit" | "career";

const starters = ["What services do you offer?", "Show me your portfolio", "Scan my website", "Check resume fit"];
const modes: { id: AssistantMode; label: string }[] = [{ id: "ask", label: "Ask" }, { id: "audit", label: "Audit" }, { id: "career", label: "Career" }];

function Icon({ name }: { name: "close" | "send" | "sparkle" | "link" | "file" }) {
  const paths = {
    close: <path d="m7 7 10 10M17 7 7 17" />,
    send: <path d="m5 4 15 8-15 8 3-8-3-8Zm3 8h12" />,
    sparkle: <path d="m12 3 1.7 5.3L19 10l-5.3 1.7L12 17l-1.7-5.3L5 10l5.3-1.7L12 3ZM19 16l.7 2.3L22 19l-2.3.7L19 22l-.7-2.3L16 19l2.3-.7L19 16Z" />,
    link: <path d="M10 13a5 5 0 0 0 7.1.1l2-2a5 5 0 0 0-7.1-7.1l-1.1 1.1M14 11a5 5 0 0 0-7.1-.1l-2 2A5 5 0 0 0 12 20l1.1-1.1" />,
    file: <path d="M14 3H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9l-6-6Zm0 0v6h6M8 15h8M8 11h2" />,
  };
  return <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">{paths[name]}</svg>;
}

function formatInline(text: string): ReactNode[] {
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\(https?:\/\/[^\s)]+\))/g);
  return parts.map((part, index) =>
    part.startsWith("**") && part.endsWith("**") ? <strong key={index}>{formatInline(part.slice(2, -2))}</strong>
      : part.startsWith("`") && part.endsWith("`") ? <code key={index}>{part.slice(1, -1)}</code>
        : part.startsWith("[") ? (() => {
          const link = part.match(/^\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)$/);
          return link ? <a key={index} href={link[2]} target="_blank" rel="noreferrer">{link[1]}</a> : part;
        })()
          : part,
  );
}

function formatAssistantAnswer(content: string) {
  const blocks: ReactNode[] = [];
  let paragraph: string[] = [];
  let bullets: string[] = [];
  const normalized = content
    .replace(/\\([`*_{}\[\]()#+.!>|~-])/g, "$1")
    .replace(/[ \t]+\n/g, "\n")
    .replace(/\n{3,}/g, "\n\n")
    .trim();

  const flushParagraph = () => {
    if (paragraph.length) {
      blocks.push(<p key={`paragraph-${blocks.length}`}>{formatInline(paragraph.join(" "))}</p>);
      paragraph = [];
    }
  };
  const flushBullets = () => {
    if (bullets.length) {
      blocks.push(<ul key={`bullets-${blocks.length}`}>{bullets.map((item, index) => <li key={index}>{formatInline(item)}</li>)}</ul>);
      bullets = [];
    }
  };

  normalized.split(/\r?\n/).forEach((line) => {
    const bullet = line.match(/^\s*[-*]\s+(.+)/);
    const heading = line.match(/^\s*#{1,4}\s+(.+)/);
    if (bullet) {
      flushParagraph();
      bullets.push(bullet[1]);
    } else if (heading) {
      flushParagraph();
      flushBullets();
      blocks.push(<h4 key={`heading-${blocks.length}`}>{formatInline(heading[1])}</h4>);
    } else if (!line.trim()) {
      flushParagraph();
      flushBullets();
    } else {
      flushBullets();
      paragraph.push(line.trim());
    }
  });
  flushParagraph();
  flushBullets();

  return blocks.length ? blocks : <p>{formatInline(normalized)}</p>;
}

function renderActions(actions?: AgentAction[]) {
  if (!actions?.length) return null;
  return <div className={styles.actions}>{actions.map((action) => <a href={action.href} key={`${action.label}-${action.href}`}>{action.label}</a>)}</div>;
}

export default function AIAssistant() {
  const [open, setOpen] = useState(false);
  const [mode, setMode] = useState<AssistantMode>("ask");
  const [messages, setMessages] = useState<UiMessage[]>([{ role: "assistant", content: "Hi, I’m AR Assistant. I can help with services, portfolio, careers, website audits, and more.", meta: { agentName: "AR Assistant", actions: [{ label: "Services", href: "/#services" }, { label: "Portfolio", href: "/portfolio" }, { label: "Careers", href: "/career" }], mode: "local" } }]);
  const [input, setInput] = useState(""); const [websiteUrl, setWebsiteUrl] = useState(""); const [resumeText, setResumeText] = useState("");
  const [resumeAttachment, setResumeAttachment] = useState<ResumeAttachment | null>(null); const [loading, setLoading] = useState(false);
  const fileRef = useRef<HTMLInputElement>(null); const messagesEndRef = useRef<HTMLDivElement>(null);
  useEffect(() => { messagesEndRef.current?.scrollIntoView({ block: "end", behavior: "smooth" }); }, [messages, loading, open]);

  const sendMessage = async (override?: string) => {
    const content = (override ?? input).trim(); if (!content && !websiteUrl && !resumeText && !resumeAttachment) return;
    const userMessage: UiMessage = { role: "user", content: content || (websiteUrl ? `Scan this website: ${websiteUrl}` : "Review my uploaded resume.") };
    setMessages((current) => [...current, userMessage]); setInput(""); setLoading(true);
    try {
      const response = await fetch("/api/ai-assistant", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message: userMessage.content, websiteUrl: websiteUrl || undefined, resumeText: resumeText || undefined, resumeFileName: resumeAttachment?.name, resumeFileData: resumeAttachment?.data, history: messages.slice(-8).map(({ role, content }) => ({ role, content })) }) });
      const data = (await response.json()) as AssistantResponse | { error: string }; if ("error" in data) throw new Error(data.error);
      setMessages((current) => [...current, { role: "assistant", content: data.answer, meta: { agentName: data.agentName, actions: data.actions, mode: data.mode } }]); setWebsiteUrl(""); setResumeText(""); setResumeAttachment(null); if (fileRef.current) fileRef.current.value = "";
    } catch { setMessages((current) => [...current, { role: "assistant", content: "I could not reach the assistant right now. Please try again in a moment.", meta: { agentName: "System", actions: [{ label: "Contact AR Digitals", href: "/contact" }], mode: "local" } }]); }
    finally { setLoading(false); }
  };
  const handleFile = async (file?: File) => { if (!file) return; if (file.size > 3_500_000) { setInput("Please upload a resume smaller than 3.5 MB for AI review."); return; } const dataUrl = await new Promise<string>((resolve, reject) => { const reader = new FileReader(); reader.onload = () => resolve(String(reader.result)); reader.onerror = () => reject(reader.error); reader.readAsDataURL(file); }); setResumeAttachment({ name: file.name, data: dataUrl.split(",")[1] ?? "" }); setResumeText(""); setInput(`Review this resume for AR Digitals roles: ${file.name}`); };
  const placeholder = mode === "audit" ? "What should we improve on this site?" : mode === "career" ? "Ask about a role or your application..." : "Ask anything about AR Digitals...";

  return <div className={styles.assistant}>
    {open && <section className={styles.panel} aria-label="AR Digitals AI Assistant">
      <header className={styles.header}><div className={styles.brand}><span className={styles.mark}><Icon name="sparkle" /></span><div><strong>AR Assistant</strong><span>AI-powered website assistant</span></div></div><button className={styles.close} type="button" onClick={() => setOpen(false)} aria-label="Close AI assistant"><Icon name="close" /></button></header>
      <div className={styles.tabs} role="tablist" aria-label="Assistant mode">{modes.map((item) => <button key={item.id} type="button" role="tab" aria-selected={mode === item.id} className={mode === item.id ? styles.tabActive : ""} onClick={() => setMode(item.id)}>{item.label}</button>)}</div>
      <div className={styles.messages} aria-live="polite">{messages.map((message, index) => <div className={`${styles.message} ${message.role === "user" ? styles.user : styles.bot}`} key={`${message.role}-${index}`}>{message.role === "assistant" && message.meta && message.meta.agentName !== "AR Assistant" && <span className={styles.meta}>{message.meta.agentName}</span>}<div className={styles.answer}>{message.role === "assistant" ? formatAssistantAnswer(message.content) : <p>{message.content}</p>}</div>{renderActions(message.meta?.actions)}</div>)}{loading && <div className={`${styles.message} ${styles.bot} ${styles.typing}`}><i /><i /><i /><span>Thinking</span></div>}<div ref={messagesEndRef} /></div>
      {messages.length < 3 && <div className={styles.starters}>{starters.map((starter) => <button type="button" key={starter} onClick={() => { if (starter === "Scan my website") setMode("audit"); if (starter === "Check resume fit") setMode("career"); setInput(starter); }}>{starter}</button>)}</div>}
      <form className={styles.composer} onSubmit={(event: FormEvent<HTMLFormElement>) => { event.preventDefault(); void sendMessage(); }}>{mode === "audit" && <label className={styles.contextField}><Icon name="link" /><input type="url" placeholder="Paste a website URL to audit" value={websiteUrl} onChange={(event) => setWebsiteUrl(event.target.value)} /></label>}{mode === "career" && <label className={styles.contextField}><Icon name="file" /><span>{resumeAttachment ? resumeAttachment.name : "Attach a resume (optional)"}</span><input ref={fileRef} type="file" accept=".txt,.md,.pdf,.docx" onChange={(event) => void handleFile(event.target.files?.[0])} /></label>}<div className={styles.composerBox}><textarea placeholder={placeholder} value={input} onChange={(event) => setInput(event.target.value)} rows={1} /><div className={styles.composerFooter}><span>{mode === "audit" ? "Website audit" : mode === "career" ? "Career assistant" : "AR Digitals"}</span><button type="submit" disabled={loading || (!input.trim() && !websiteUrl && !resumeAttachment && !resumeText)} aria-label="Send message"><Icon name="send" /></button></div></div></form>
    </section>}
    <button className={styles.toggle} type="button" onClick={() => setOpen((value) => !value)} aria-expanded={open}><span><Icon name="sparkle" /></span><strong>Ask AI</strong></button>
  </div>;
}
