export async function POST(request: Request) {
  try {
    const backendUrl = process.env.PYTHON_AGENT_URL || "http://127.0.0.1:8000/chat";
    const body = await request.text();
    const response = await fetch(backendUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body,
    });

    if (!response.ok) {
      return Response.json(
        { error: "Python AI backend is not available. Start ai-backend on port 8000 and try again." },
        { status: 502 }
      );
    }

    const data = await response.json();
    return Response.json(data);
  } catch {
    return Response.json(
      { error: "Python AI backend is not available. Start ai-backend on port 8000 and try again." },
      { status: 502 }
    );
  }
}
