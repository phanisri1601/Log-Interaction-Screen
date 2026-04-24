export async function sendChatMessage(payload) {
  const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
  const response = await fetch(`${apiBaseUrl}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error("Failed to process chat message.");
  }
  return response.json();
}

export async function getLatestInteraction() {
  const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
  const response = await fetch(`${apiBaseUrl}/api/interaction/latest`);
  if (!response.ok) {
    throw new Error("Failed to load latest interaction.");
  }
  return response.json();
}
