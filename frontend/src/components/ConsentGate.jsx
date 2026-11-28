import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Capacitor } from "@capacitor/core";
import { App as CapApp } from "@capacitor/app";
import { ShieldCheck } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ROUTES } from "@/constants/routes";
import { recordConsent } from "@/api/consent";
import {
  REQUIRED_ITEMS,
  hasValidConsent,
  markSynced,
  needsSync,
  saveConsent,
} from "@/lib/legal";

// People must be able to READ the legal pages before accepting them.
const LEGAL_PATHS = new Set([ROUTES.TERMS, ROUTES.PRIVACY]);

const CHECKS = [
  {
    id: "terms",
    label: (
      <>
        I have read and agree to the{" "}
        <Link to={ROUTES.TERMS} className="font-medium text-primary underline">
          Terms of Use
        </Link>{" "}
        and the{" "}
        <Link to={ROUTES.PRIVACY} className="font-medium text-primary underline">
          Privacy Policy
        </Link>
        .
      </>
    ),
  },
  {
    id: "not_medical_advice",
    label:
      "I understand Vaeda gives general guidance only. It does not diagnose, prescribe or replace a doctor, and it is not for emergencies.",
  },
  {
    id: "ai_processing",
    label:
      "I understand the symptoms, photos and medicine names I submit are sent to third-party AI and web services to produce results.",
  },
  { id: "age_18", label: "I am 18 years old or older." },
];

/**
 * Blocks the app until the person accepts the current Terms, Privacy Policy
 * and the medical / AI notices. The acceptance is saved on the device and
 * also logged on the server (POST /consent, best effort - it is retried on
 * the next launch if the network was down).
 */
export function ConsentGate({ children }) {
  const { pathname } = useLocation();
  const [accepted, setAccepted] = useState(() => hasValidConsent());
  const [checked, setChecked] = useState({});
  const [declined, setDeclined] = useState(false);

  useEffect(() => {
    if (accepted && needsSync()) {
      recordConsent(REQUIRED_ITEMS)
        .then(() => markSynced())
        .catch(() => {});
    }
  }, [accepted]);

  if (accepted || LEGAL_PATHS.has(pathname)) return children;

  const allChecked = CHECKS.every((c) => checked[c.id]);

  async function handleAccept() {
    saveConsent(REQUIRED_ITEMS);
    setAccepted(true);
    try {
      await recordConsent(REQUIRED_ITEMS);
      markSynced();
    } catch {
      // stays unsynced; retried on next launch
    }
  }

  function handleDecline() {
    if (Capacitor.isNativePlatform()) CapApp.exitApp();
    else setDeclined(true);
  }

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto bg-[var(--color-bg)] p-4">
      <div className="mx-auto my-6 max-w-lg space-y-5 rounded-[var(--radius-card)] border border-border bg-surface p-5">
        <div className="flex items-center gap-2">
          <ShieldCheck className="size-6 text-primary" />
          <h1 className="font-display text-2xl font-medium text-ink">Before you start</h1>
        </div>

        <ul className="space-y-3 text-base text-ink-soft">
          <li>
            <strong className="text-ink">Not a doctor.</strong> Vaeda helps you decide what to do
            next. In an emergency call <strong>112</strong> or use SOS.
          </li>
          <li>
            <strong className="text-ink">What we collect.</strong> Your account details, the
            symptoms and photos you submit, health passport details, reminders and documents you
            save. Location and microphone only if you allow them.
          </li>
          <li>
            <strong className="text-ink">Who handles it.</strong> Symptom text and photos go to
            third-party AI services (currently Groq and Google Gemini). Some free AI services may
            use submitted content to improve their products. Our servers run on cloud providers
            that may be outside India.
          </li>
          <li>
            <strong className="text-ink">Your choices.</strong> You can ask us to correct or delete
            your data or withdraw consent at any time (see the Privacy Policy).
          </li>
        </ul>

        <div className="space-y-3">
          {CHECKS.map((c) => (
            <label key={c.id} className="flex cursor-pointer items-start gap-3 text-base text-ink">
              <input
                type="checkbox"
                className="mt-1 size-5 shrink-0 accent-[var(--color-primary)]"
                checked={!!checked[c.id]}
                onChange={(e) => setChecked((prev) => ({ ...prev, [c.id]: e.target.checked }))}
              />
              <span>{c.label}</span>
            </label>
          ))}
        </div>

        {declined && (
          <p className="rounded-[var(--radius-control)] bg-warning-light p-3 text-sm text-ink">
            You need to accept to use Vaeda. You can close this page now.
          </p>
        )}

        <div className="flex gap-3">
          <Button type="button" variant="outline" className="flex-1" onClick={handleDecline}>
            Decline
          </Button>
          <Button type="button" className="flex-1" disabled={!allChecked} onClick={handleAccept}>
            I agree
          </Button>
        </div>
      </div>
    </div>
  );
}
