import { NavLink } from "react-router-dom";
import { LayoutGrid, Stethoscope, BookHeart, Clock, Menu } from "lucide-react";
import { ROUTES } from "@/constants/routes";

const TABS = [
  { label: "Home", to: ROUTES.DASHBOARD, icon: LayoutGrid },
  { label: "Check", to: ROUTES.SYMPTOM_ANALYSIS, icon: Stethoscope },
  { label: "Passport", to: ROUTES.PASSPORT, icon: BookHeart },
  { label: "History", to: ROUTES.HISTORY, icon: Clock },
];

const tabClass = (active) =>
  `flex min-w-0 flex-1 flex-col items-center gap-1 pb-2 pt-2.5 text-xs font-medium ${
    active ? "text-primary" : "text-ink-faint"
  }`;

/** Bottom tab bar for phones. "More" opens the full menu (reminders, medicines, ...). */
export function BottomNav({ onMore }) {
  return (
    <nav
      aria-label="Main"
      className="flex border-t border-border bg-surface pb-[env(safe-area-inset-bottom)]"
    >
      {TABS.map(({ label, to, icon: Icon }) => (
        <NavLink key={to} to={to} className={({ isActive }) => tabClass(isActive)}>
          <Icon className="size-6" />
          {label}
        </NavLink>
      ))}
      <button type="button" onClick={onMore} className={tabClass(false)}>
        <Menu className="size-6" />
        More
      </button>
    </nav>
  );
}
