const CONSENT_KEY = "vaeda-cookie-consent";

export function getAnalyticsConsent() {
  try {
    return window.localStorage.getItem(CONSENT_KEY) === "accepted";
  } catch {
    return false;
  }
}

export function setAnalyticsConsent(accepted) {
  window.localStorage.setItem(CONSENT_KEY, accepted ? "accepted" : "rejected");
  window.dispatchEvent(
    new CustomEvent("vaeda:consent", {
      detail: { analytics: accepted },
    }),
  );
}

export function trackEvent(name, parameters = {}) {
  if (!getAnalyticsConsent()) return;

  if (typeof window.gtag === "function") {
    window.gtag("event", name, parameters);
  }

  window.dispatchEvent(
    new CustomEvent("vaeda:analytics", {
      detail: { name, parameters },
    }),
  );
}
