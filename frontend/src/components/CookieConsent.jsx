import { useState } from "react";
import { Button } from "@/components/ui/button";
import { setAnalyticsConsent } from "@/lib/analytics";

const CONSENT_KEY = "vaeda-cookie-consent";

export function CookieConsent() {
  const [visible, setVisible] = useState(() => {
    try {
      return !window.localStorage.getItem(CONSENT_KEY);
    } catch {
      return true;
    }
  });

  const choose = (accepted) => {
    setAnalyticsConsent(accepted);
    setVisible(false);
  };

  if (!visible) return null;

  return (
    <aside
      role="dialog"
      aria-label="Cookie consent"
      className="fixed bottom-4 left-4 right-4 z-[100] mx-auto max-w-xl rounded-[var(--radius-card)] border border-border bg-surface p-4 shadow-pop"
    >
      <p className="text-sm font-semibold text-ink">Privacy preference</p>
      <p className="mt-1 text-xs leading-5 text-ink-soft">
        Vaeda uses essential browser storage to keep you signed in. Optional analytics
        are disabled unless you consent.
      </p>
      <div className="mt-3 flex flex-wrap justify-end gap-2">
        <Button type="button" variant="ghost" size="sm" onClick={() => choose(false)}>
          Reject optional
        </Button>
        <Button type="button" size="sm" onClick={() => choose(true)}>
          Accept optional
        </Button>
      </div>
    </aside>
  );
}
