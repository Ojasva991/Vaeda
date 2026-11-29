import { Link, useLocation, useNavigate } from "react-router-dom";
import { ArrowLeft, Siren } from "lucide-react";
import { ROUTES } from "@/constants/routes";

const TITLES = {
  [ROUTES.DASHBOARD]: "Home",
  [ROUTES.SYMPTOM_ANALYSIS]: "Check symptoms",
  [ROUTES.ANALYSIS_RESULT]: "Your result",
  [ROUTES.PASSPORT]: "Health Passport",
  [ROUTES.HISTORY]: "History",
  [ROUTES.REMINDERS]: "Reminders",
  [ROUTES.DRUG_INTERACTIONS]: "Medicine checker",
  [ROUTES.CAREGIVERS]: "Caregivers",
  [ROUTES.ADMIN_ANALYTICS]: "Admin",
  [ROUTES.SOS]: "Emergency SOS",
};

/** Compact top bar for phones: back arrow (or logo), page title, SOS shortcut. */
export function MobileTopBar() {
  const { pathname } = useLocation();
  const navigate = useNavigate();
  const isHome = pathname === ROUTES.DASHBOARD;
  const title = TITLES[pathname] ?? "Vaeda";
  const canGoBack = (window.history.state?.idx ?? 0) > 0;

  return (
    <header className="flex items-center gap-3 border-b border-border bg-surface px-4 pb-3 pt-[calc(0.75rem+env(safe-area-inset-top))]">
      {isHome || !canGoBack ? (
        <svg width="26" height="26" viewBox="0 0 100 100" fill="none" aria-hidden="true" className="shrink-0">
          <polyline
            points="14,22 38,74 46,52 53,80 60,52 86,22"
            fill="none"
            stroke="var(--color-success)"
            strokeWidth="10"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
      ) : (
        <button
          type="button"
          onClick={() => navigate(-1)}
          aria-label="Back"
          className="-ml-1 flex size-10 shrink-0 items-center justify-center rounded-full text-ink active:bg-[var(--color-mist)]"
        >
          <ArrowLeft className="size-6" />
        </button>
      )}
      <h1 className="min-w-0 flex-1 truncate font-display text-xl font-medium text-ink">{title}</h1>
      {pathname !== ROUTES.SOS && (
        <Link
          to={ROUTES.SOS}
          className="flex h-10 shrink-0 items-center gap-1.5 rounded-full bg-danger px-4 text-sm font-semibold text-white active:opacity-80"
        >
          <Siren className="size-4" /> SOS
        </Link>
      )}
    </header>
  );
}
