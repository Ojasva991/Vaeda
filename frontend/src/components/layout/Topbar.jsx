import { Menu, Siren } from "lucide-react";
import { Link, useLocation } from "react-router-dom";
import { Button } from "@/components/ui/button";
import { ROUTES } from "@/constants/routes";
import { ShareButton } from "@/components/ShareButton";

const TITLES = {
  [ROUTES.DASHBOARD]: "Dashboard",
  [ROUTES.SYMPTOM_ANALYSIS]: "Symptom Analysis",
  [ROUTES.ANALYSIS_RESULT]: "Analysis Result",
  [ROUTES.PASSPORT]: "Health Passport",
  [ROUTES.HISTORY]: "History",
  [ROUTES.SOS]: "Emergency SOS",
};

const BREADCRUMB_LABELS = {
  [ROUTES.DASHBOARD]: "Dashboard",
  [ROUTES.SYMPTOM_ANALYSIS]: "Symptom Analysis",
  [ROUTES.ANALYSIS_RESULT]: "Analysis Result",
  [ROUTES.PASSPORT]: "Health Passport",
  [ROUTES.HISTORY]: "History",
  [ROUTES.REMINDERS]: "Reminders",
  [ROUTES.DRUG_INTERACTIONS]: "Medicine Checker",
  [ROUTES.CAREGIVERS]: "Caregivers",
  [ROUTES.CAREGIVER_PATIENT]: "Patient View",
  [ROUTES.ADMIN_ANALYTICS]: "Admin Analytics",
  [ROUTES.SOS]: "Emergency SOS",
};

export function Topbar({ onMenuClick }) {
  const { pathname } = useLocation();
  const title = TITLES[pathname] ?? "Vaeda";

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b border-border bg-surface/90 px-4 backdrop-blur sm:px-6">
      <div className="flex items-center gap-3">
        <button
          onClick={onMenuClick}
          className="rounded-md p-2 text-ink-soft hover:bg-[var(--color-mist)] lg:hidden"
          aria-label="Open menu"
        >
          <Menu className="size-5" />
        </button>
        <div className="min-w-0">
          {pathname !== ROUTES.DASHBOARD && (
            <nav aria-label="Breadcrumb" className="mb-0.5 text-xs text-ink-faint">
              <ol className="flex items-center gap-1">
                <li>
                  <Link to={ROUTES.DASHBOARD} className="hover:text-primary">
                    Dashboard
                  </Link>
                </li>
                <li aria-hidden="true">/</li>
                <li className="truncate text-ink-soft" aria-current="page">
                  {BREADCRUMB_LABELS[pathname] ?? title}
                </li>
              </ol>
            </nav>
          )}
          <h1 className="font-display text-base font-semibold text-ink sm:text-lg">{title}</h1>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <ShareButton />
        {pathname !== ROUTES.SOS && (
          <Button asChild variant="danger" size="sm">
            <Link to={ROUTES.SOS}>
              <Siren className="size-4" />
              <span className="hidden sm:inline">SOS</span>
            </Link>
          </Button>
        )}
      </div>
    </header>
  );
}
