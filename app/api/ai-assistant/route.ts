function localReply(message: string) {
  const query = message.toLowerCase();
  if (/service|offer|what do you do/.test(query)) {
    return {
      agentName: "AR Assistant",
      answer: "AR Digitals offers social media marketing, Google Ads, branding and graphic design, website design, SEO, online reputation management, influencer marketing, and creative production. Tell me your business type and goal, and I can suggest a good starting point.",
      actions: [{ label: "Explore services", href: "/#services" }, { label: "Contact AR Digitals", href: "/contact" }],
      mode: "local" as const,
    };
  }
  if (/career|job|intern|resume|hiring/.test(query)) {
    return {
      agentName: "AR Assistant",
      answer: "AR Digitals has Video Editor and Graphic Designer opportunities, with internships for students and freshers interested in design, editing, social media, and branding. You can review openings and apply on the careers page.",
      actions: [{ label: "View careers", href: "/career" }, { label: "Apply now", href: "/career/apply" }],
      mode: "local" as const,
    };
  }
  if (/portfolio|work|project|reel/.test(query)) {
    return {
      agentName: "AR Assistant",
      answer: "The portfolio includes campaign creatives, short-form video, packaging, motion graphics, and brand identity work. Browse the portfolio to see examples.",
      actions: [{ label: "View portfolio", href: "/portfolio" }],
      mode: "local" as const,
    };
  }
  return {
    agentName: "AR Assistant",
    answer: "I can help with AR Digitals services, portfolio, and careers. For a detailed answer, the AI service is temporarily unavailable. Please contact the team and they can help directly.",
    actions: [{ label: "Contact AR Digitals", href: "/contact" }],
    mode: "local" as const,
  };
}

export async function POST(request: Request) {
  try {
    const body = await request.text();
    const parsedBody = JSON.parse(body) as { message?: string };
    const backendUrl = process.env.PYTHON_AGENT_URL;

    if (!backendUrl) {
      return Response.json(localReply(parsedBody.message ?? ""));
    }

    const response = await fetch(backendUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body,
    });

    if (!response.ok) return Response.json(localReply(parsedBody.message ?? ""));

    const data = await response.json();
    return Response.json(data);
  } catch {
    return Response.json(localReply(""));
  }
}
