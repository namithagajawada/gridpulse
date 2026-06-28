// const BASE_URL = "http://localhost:8000";

// async function request(path, options = {}) {
//   const res = await fetch(`${BASE_URL}${path}`, {
//     headers: { "Content-Type": "application/json" },
//     ...options,
//   });
//   if (!res.ok) throw new Error(`API error ${res.status} on ${path}`);
//   return res.json();
// }

// export const api = {
//   listAccounts: () => request("/api/accounts"),
//   getAccount: (id) => request(`/api/accounts/${id}`),
//   submitInteraction: (payload) =>
//     request("/api/interactions", { method: "POST", body: JSON.stringify(payload) }),
//   reviewRecommendation: (payload) =>
//     request("/api/recommendations/review", { method: "POST", body: JSON.stringify(payload) }),
//   submitOutcome: (payload) =>
//     request("/api/outcomes", { method: "POST", body: JSON.stringify(payload) }),
//   listKnowledge: () => request("/api/knowledge"),
// };

const BASE_URL = "http://localhost:8000";

async function request(path, options = {}) {
  const res = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) throw new Error(`API error ${res.status} on ${path}`);
  return res.json();
}

export const api = {
  listAccounts: () => request("/api/accounts"),
  getAccount: (id) => request(`/api/accounts/${id}`),
  submitInteraction: (payload) =>
    request("/api/interactions", { method: "POST", body: JSON.stringify(payload) }),
  reviewRecommendation: (payload) =>
    request("/api/recommendations/review", { method: "POST", body: JSON.stringify(payload) }),
  submitOutcome: (payload) =>
    request("/api/outcomes", { method: "POST", body: JSON.stringify(payload) }),
  listKnowledge: () => request("/api/knowledge"),
  getMetrics: () => request("/api/metrics"),
  createAccount: (payload) =>
    request("/api/accounts", { method: "POST", body: JSON.stringify(payload) }),
  deleteAccount: (id) => request(`/api/accounts/${id}`, { method: "DELETE" }),
};