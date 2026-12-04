const baseUrl = import.meta.env?.VITE_API_BASE_URL || "http://localhost:8000";

export async function request(path, { method = "GET", token, body, fetcher = fetch } = {}) {
  let result;
  try {
    result = await fetcher(baseUrl + path, {
      method,
      headers: {
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...(body ? { "Content-Type": "application/json" } : {}),
      },
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error("Unable to reach TraceGuard. Check your connection and try again.");
  }
  if (result.status === 204) return null;
  const data = await result.json().catch(() => null);
  if (!result.ok) {
    const message = typeof data?.detail === "string" ? data.detail :
      result.status === 422 ? "Check the form fields and try again." : "Request failed. Try again.";
    throw Object.assign(new Error(message), { status: result.status });
  }
  return data;
}
