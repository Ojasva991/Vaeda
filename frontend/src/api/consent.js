import { Capacitor } from "@capacitor/core";
import { apiClient } from "./client";
import { PRIVACY_VERSION, TERMS_VERSION, getAnonId } from "@/lib/legal";

/** Tells the server that this device accepted the current Terms/Privacy (best effort). */
export async function recordConsent(items) {
  const { data } = await apiClient.post("/consent", {
    anon_id: getAnonId(),
    terms_version: TERMS_VERSION,
    privacy_version: PRIVACY_VERSION,
    accepted_items: items,
    platform: Capacitor.getPlatform(),
  });
  return data;
}
