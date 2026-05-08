const BASE = import.meta.env.VITE_API_URL;

export async function fetchDemo() {
  const res = await fetch(`${BASE}/demo`);
  if (!res.ok) throw new Error("Demo fetch failed");
  return res.json();
}

export async function runAssessment(payload) {
  const res = await fetch(`${BASE}/assess`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.detail || "Assessment failed");
  }
  return res.json();
}

export async function pingApi() {
  try {
    const res = await fetch(`${BASE}/health`, {
      signal: AbortSignal.timeout(3000),
    });
    return res.ok;
  } catch {
    return false;
  }
}

