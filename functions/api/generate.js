// Cloudflare Pages Function: POST /api/generate
// Real Groq generation when GROQ_API_KEY secret is set in Cloudflare.
// Falls back to a clear error so the demo app can use its local mock.
export async function onRequestPost(context) {
  const json = (obj, status = 200) => new Response(JSON.stringify(obj), {
    status, headers: { "content-type": "application/json", "cache-control": "no-store" }
  });
  let body;
  try { body = await context.request.json(); } catch { return json({ error: "invalid json" }, 400); }
  const lines = Array.isArray(body.lines) ? body.lines.map(String).map(s => s.trim()).filter(Boolean).slice(0, 50) : [];
  if (!lines.length) return json({ error: "no requirement lines" }, 400);
  if (lines.join(" ").length > 8000) return json({ error: "requirement too large" }, 413);
  if (/\b(ssn|social security|credit card|api[_ -]?key)\b/i.test(lines.join(" ")))
    return json({ error: "sensitive data flagged, synthetic only" }, 422);
  const key = context.env.GROQ_API_KEY;
  if (!key) return json({ error: "groq not configured", fallback: "mock" }, 503);
  const prompt = "Generate test cases for these synthetic requirement lines. " +
    "Return ONLY JSON: {\"cases\":[{\"title\":\"\",\"type\":\"positive|negative|edge|boundary\",\"priority\":\"P0|P1|P2\",\"line\":0,\"expected\":\"\"}]}. " +
    "line is 0-based index. Max 4 cases per line. Lines:\n" +
    lines.map((l, i) => i + ": " + l).join("\n");
  const res = await fetch("https://api.groq.com/openai/v1/chat/completions", {
    method: "POST",
    headers: { "authorization": "Bearer " + key, "content-type": "application/json" },
    body: JSON.stringify({
      model: context.env.GROQ_MODEL || "openai/gpt-oss-20b",
      temperature: 0.2, max_tokens: 2000,
      response_format: { type: "json_object" },
      messages: [{ role: "user", content: prompt }]
    })
  });
  if (!res.ok) return json({ error: "groq request failed", status: res.status, fallback: "mock" }, 502);
  const data = await res.json();
  let parsed;
  try { parsed = JSON.parse(data.choices[0].message.content); }
  catch { return json({ error: "groq returned invalid json", fallback: "mock" }, 502); }
  const cases = (parsed.cases || []).slice(0, 200).map((c, i) => ({
    id: "TC-" + String(i + 1).padStart(3, "0"),
    title: String(c.title || "Test case").slice(0, 300),
    type: ["positive","negative","edge","boundary"].includes(c.type) ? c.type : "positive",
    priority: ["P0","P1","P2"].includes(c.priority) ? c.priority : "P1",
    line: Math.min(Math.max(parseInt(c.line) || 0, 0), lines.length - 1),
    expected: String(c.expected || "").slice(0, 500)
  }));
  return json({ source: "groq", cases });
}
export async function onRequestGet() {
  return new Response(JSON.stringify({ ok: true, endpoint: "POST /api/generate" }),
    { headers: { "content-type": "application/json" } });
}
