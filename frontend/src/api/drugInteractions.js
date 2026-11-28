import { apiClient } from "./client";

/**
 * POST /drug-interactions/check - public, no auth required.
 * One or more medicines. Returns the local India-medicine overview for each
 * and, with two or more, the interactions found in our curated list.
 * Deterministic on the backend (no AI call) - see app/interactions/matcher.py.
 */
export async function checkDrugInteractions(drugs) {
  const { data } = await apiClient.post("/drug-interactions/check", { drugs });
  return data;
}

/**
 * POST /drug-interactions/more-info - web-grounded overview of ONE medicine
 * (Gemini + Google Search). `available: false` means the lookup could not be
 * done; the response still carries `search_url`, a plain Google link.
 */
export async function getMoreInfo(name) {
  const { data } = await apiClient.post("/drug-interactions/more-info", { name });
  return data;
}

export function googleSearchUrl(name) {
  return `https://www.google.com/search?q=${encodeURIComponent(`${name} medicine uses side effects`)}`;
}
