import { NavLink } from "react-router-dom";
import { useState } from "react";
import { LayoutGrid, Stethoscope, BookHeart, Clock, Bell, Pill, Users, Siren, ShieldCheck, LogOut, MessageSquare } from "lucide-react";
import { ROUTES } from "@/constants/routes";
import { useAuth } from "@/context/AuthContext";
import { cn } from "@/lib/utils";
import { apiClient } from "@/api/client";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { LegalLinks } from "@/components/LegalLinks";

const NAV_ITEMS = [
  { label: "Dashboard", to: ROUTES.DASHBOARD, icon: LayoutGrid },
  { label: "Symptom Analysis", to: ROUTES.SYMPTOM_ANALYSIS, icon: Stethoscope },
  { label: "Health Passport", to: ROUTES.PASSPORT, icon: BookHeart },
  { label: "History", to: ROUTES.HISTORY, icon: Clock },
  { label: "Reminders", to: ROUTES.REMINDERS, icon: Bell },
  { label: "Drug Interactions", to: ROUTES.DRUG_INTERACTIONS, icon: Pill },
  { label: "Caregivers", to: ROUTES.CAREGIVERS, icon: Users },
  { label: "SOS", to: ROUTES.SOS, icon: Siren, danger: true },
];

// UI convenience only - NOT the security boundary either way. The real
// gate is the backend's require_admin (app/auth/admin.py), which checks
// the database role. Two conditions here, both transitional-safe:
// - user.role === "admin": the real, current mechanism (set via
//   app/scripts/grant_admin.py or POST /admin/users/{id}/role).
// - VITE_ADMIN_USER_IDS: kept only so someone already logged in from
//   before this change (whose stored session predates the `role`
//   field) doesn't lose the link until they next log in. Safe to
//   remove once that's no longer a concern.
const ADMIN_USER_IDS = (import.meta.env.VITE_ADMIN_USER_IDS || "")
  .split(",")
  .map((id) => id.trim())
  .filter(Boolean);

export function Sidebar({ className, onNavigate }) {
  const { user, logout } = useAuth();
  const [contactOpen, setContactOpen] = useState(false);
  const [contactStatus, setContactStatus] = useState("");
  const [contactSending, setContactSending] = useState(false);
  const isAdmin = user?.role === "admin" || (user?.userId && ADMIN_USER_IDS.includes(user.userId));
  const navItems = isAdmin
    ? [
        ...NAV_ITEMS,
        { label: "Admin Analytics", to: ROUTES.ADMIN_ANALYTICS, icon: ShieldCheck },
      ]
    : NAV_ITEMS;

  return (
    <aside
      className={cn(
        "flex h-full w-64 flex-col bg-[var(--color-abyss)] border-r border-[var(--color-abyss-line)]",
        className
      )}
    >
      <div className="flex h-16 items-center gap-2.5 px-5 border-b border-[var(--color-abyss-line)]">
        <svg width="22" height="22" viewBox="0 0 100 100" fill="none" className="shrink-0">
          <polyline
            points="14,22 38,74 46,52 53,80 60,52 86,22"
            fill="none"
            stroke="var(--color-success)"
            strokeWidth="10"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
        </svg>
        <span className="font-display text-[1.05rem] font-medium tracking-tight text-[#FBFAF7]">
          vaeda
        </span>
      </div>

      <nav className="flex-1 space-y-1 p-3">
        {navItems.map(({ label, to, icon: Icon, danger }) => (
          <NavLink
            key={to}
            to={to}
            onClick={onNavigate}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 rounded-r-md border-l-2 px-3.5 py-2.5 text-sm font-medium transition-colors",
                isActive
                  ? danger
                    ? "border-danger bg-danger/10 text-danger"
                    : "border-primary bg-primary/10 text-[var(--color-primary-light)]"
                  : "border-transparent text-[var(--color-abyss-ink-soft)] hover:bg-white/5 hover:text-[#FBFAF7]"
              )
            }
          >
            <Icon className="size-[18px] shrink-0" />
            {label}
          </NavLink>
        ))}
      </nav>

      <div className="border-t border-[var(--color-abyss-line)] p-3">
        <Dialog open={contactOpen} onOpenChange={setContactOpen}>
          <DialogTrigger asChild>
            <button
              type="button"
              className="mb-2 flex w-full items-center gap-3 rounded-[var(--radius-control)] px-3 py-2 text-sm font-medium text-[var(--color-abyss-ink-soft)] transition-colors hover:bg-white/5 hover:text-[#FBFAF7]"
            >
              <MessageSquare className="size-[18px]" />
              Contact Support
            </button>
          </DialogTrigger>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Contact Support</DialogTitle>
              <DialogDescription>
                Send a support request to the Vaeda team.
              </DialogDescription>
            </DialogHeader>
            <form
              className="space-y-3"
              onSubmit={async (event) => {
                event.preventDefault();
                const form = new FormData(event.currentTarget);
                setContactSending(true);
                setContactStatus("");
                try {
                  await apiClient.post("/contact", {
                    name: String(form.get("name") || ""),
                    email: String(form.get("email") || ""),
                    subject: String(form.get("subject") || ""),
                    message: String(form.get("message") || ""),
                  });
                  setContactStatus("Your message has been sent.");
                  event.currentTarget.reset();
                } catch (error) {
                  setContactStatus(error.message || "Unable to send your message.");
                } finally {
                  setContactSending(false);
                }
              }}
            >
              <Input name="name" required maxLength={100} defaultValue={user?.name ?? ""} placeholder="Name" />
              <Input name="email" type="email" required maxLength={254} defaultValue={user?.email ?? ""} placeholder="Email" />
              <Input name="subject" required maxLength={150} placeholder="Subject" />
              <Textarea name="message" required minLength={10} maxLength={3000} placeholder="How can we help?" />
              {contactStatus && (
                <p role="status" className="text-xs text-ink-soft">{contactStatus}</p>
              )}
              <DialogFooter>
                <Button type="submit" disabled={contactSending}>
                  {contactSending ? "Sending..." : "Send message"}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
        <LegalLinks className="mb-2 px-3 text-[var(--color-abyss-ink-faint)]" />
        <div className="flex items-center gap-3 rounded-[var(--radius-control)] px-2 py-2">
          <div className="flex size-9 shrink-0 items-center justify-center rounded-full bg-primary text-[#E4F3EF] font-display text-sm font-medium">
            {user?.name?.[0]?.toUpperCase() ?? "?"}
          </div>
          <div className="min-w-0 flex-1">
            <p className="truncate text-sm font-medium text-[#FBFAF7]">{user?.name ?? "Guest"}</p>
            <p className="truncate text-xs text-[var(--color-abyss-ink-faint)]">{user?.email}</p>
          </div>
          <button
            onClick={logout}
            aria-label="Log out"
            className="rounded-md p-1.5 text-[var(--color-abyss-ink-faint)] transition-colors hover:bg-white/10 hover:text-danger"
          >
            <LogOut className="size-4" />
          </button>
        </div>
      </div>
    </aside>
  );
}
