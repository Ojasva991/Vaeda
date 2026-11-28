/**
 * Legal settings and consent bookkeeping.
 *
 * FILL IN the OPERATOR_* values below before publishing: they appear in the
 * Terms of Use and Privacy Policy pages. And have a lawyer read both pages
 * (src/pages/Terms.jsx and Privacy.jsx) - they are drafts written to match
 * what the app actually does today, not legal advice.
 *
 * When you change either text in a way that matters to users, change the
 * matching VERSION below: everyone is then asked to accept again.
 */
export const TERMS_VERSION = "2026-11-28";
export const PRIVACY_VERSION = "2026-11-28";

export const OPERATOR_NAME = "Ojasva Upadhyay";
export const CONTACT_EMAIL = "ojasvaupadhyay@gmail.com";
export const GRIEVANCE_OFFICER = "Ojasva Upadhyay, ojasvaupadhyay@gmail.com";
export const GOVERNING_CITY = "Indore, India";

// Everything the person must agree to before using the app.
export const REQUIRED_ITEMS = ["terms", "privacy", "not_medical_advice", "ai_processing", "age_18"];

const KEY = "vaeda_consent_v1";
const ANON_KEY = "vaeda_anon_id";

function read(key) {
  try {
    return window.localStorage.getItem(key);
  } catch {
    return null;
  }
}

function write(key, value) {
  try {
    window.localStorage.setItem(key, value);
  } catch {
    // storage blocked: the person will simply be asked again next time
  }
}

export function getAnonId() {
  let id = read(ANON_KEY);
  if (!id) {
    id =
      typeof crypto !== "undefined" && crypto.randomUUID
        ? crypto.randomUUID()
        : `anon-${Date.now()}-${Math.random().toString(36).slice(2, 10)}`;
    write(ANON_KEY, id);
  }
  return id;
}

export function getStoredConsent() {
  try {
    return JSON.parse(read(KEY) ?? "null");
  } catch {
    return null;
  }
}

/** True only if the saved acceptance covers the CURRENT text versions and all required items. */
export function hasValidConsent() {
  const c = getStoredConsent();
  return !!(
    c &&
    c.terms === TERMS_VERSION &&
    c.privacy === PRIVACY_VERSION &&
    REQUIRED_ITEMS.every((item) => c.items?.includes(item))
  );
}

export function saveConsent(items) {
  write(
    KEY,
    JSON.stringify({
      terms: TERMS_VERSION,
      privacy: PRIVACY_VERSION,
      items,
      acceptedAt: new Date().toISOString(),
      synced: false,
    })
  );
}

export function needsSync() {
  const c = getStoredConsent();
  return !!c && c.synced === false;
}

export function markSynced() {
  const c = getStoredConsent();
  if (c) write(KEY, JSON.stringify({ ...c, synced: true }));
}
