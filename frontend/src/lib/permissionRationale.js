/**
 * "Why do you need this?" screens shown BEFORE Android's own permission
 * dialog (location, microphone, notifications). Each one is shown once, the
 * first time; if the person says "Not now" they are asked again next time.
 *
 * Usage:  if (!(await askRationale("location"))) return;  // then ask the system
 */
export const RATIONALES = {
  location: {
    title: "Allow location?",
    body: "Vaeda uses your location only when you tap hospital search in SOS, to find hospitals near you. It is used for that search and is not saved by Vaeda. The search is done with OpenStreetMap, which receives your coordinates.",
  },
  microphone: {
    title: "Allow the microphone?",
    body: "Vaeda listens only while you use the mic button, to turn your speech into text for the symptom box. Your phone's speech service (for example Google's) processes the audio.",
  },
  notifications: {
    title: "Allow notifications?",
    body: "Vaeda sends a notification at the time of each reminder you create, such as a medicine reminder. You can turn this off at any time.",
  },
};

const SEEN_KEY = "vaeda_rationale_seen";
const listeners = new Set();
let pending = null;

function seenSet() {
  try {
    return new Set(JSON.parse(window.localStorage.getItem(SEEN_KEY) ?? "[]"));
  } catch {
    return new Set();
  }
}

function markSeen(kind) {
  try {
    const seen = seenSet();
    seen.add(kind);
    window.localStorage.setItem(SEEN_KEY, JSON.stringify([...seen]));
  } catch {
    // ignore
  }
}

function emit() {
  listeners.forEach((fn) => fn(pending ? pending.kind : null));
}

export function subscribeRationale(fn) {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

/** Resolves true when the person may continue to the system prompt. */
export function askRationale(kind) {
  if (!RATIONALES[kind] || seenSet().has(kind)) return Promise.resolve(true);
  return new Promise((resolve) => {
    pending = { kind, resolve };
    emit();
  });
}

export function answerRationale(ok) {
  if (!pending) return;
  const { kind, resolve } = pending;
  pending = null;
  if (ok) markSeen(kind);
  resolve(ok);
  emit();
}
