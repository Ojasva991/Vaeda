import { useCallback, useEffect, useState } from "react";
import { Stethoscope, BookHeart, Siren, ArrowRight, Droplet, Phone, ShieldCheck, Clock, Bell, Pill, Users } from "lucide-react";
import { Link } from "react-router-dom";
import { FeatureCard } from "@/components/dashboard/FeatureCard";
import { StatCard } from "@/components/dashboard/StatCard";
import { Button } from "@/components/ui/button";
import { PulseLine } from "@/components/common/PulseLine";
import { useAuth } from "@/context/AuthContext";
import { getPassport } from "@/api/passport";
import { ROUTES } from "@/constants/routes";
import { useIsMobile } from "@/hooks/useIsMobile";

export default function Dashboard() {
  const { user } = useAuth();
  const isMobile = useIsMobile();
  const firstName = user?.name?.split(" ")[0] ?? "there";

  // The Dashboard's stat row only ever shows fields that genuinely exist
  // on the Health Passport (see src/api/passport.js) - age, blood group,
  // and whether an emergency contact is on file. There is deliberately
  // no numeric "risk score" or "recent activity" card here: the backend
  // has no such endpoint (GET /analyze returns a one-off result, not a
  // history list, and there's no scoring concept in the API at all).
  // TODO(backend): if/when a GET /history/{user_id} endpoint exists,
  // a real "last check-in" stat could be added here instead of omitted.
  const [passport, setPassport] = useState(null);
  const [isLoadingPassport, setIsLoadingPassport] = useState(true);

  const loadPassport = useCallback(async () => {
    setIsLoadingPassport(true);
    try {
      const data = await getPassport(user.userId);
      setPassport(data);
    } catch {
      // 404 just means no passport yet - a normal, expected state here,
      // not an error worth surfacing on the Dashboard itself (the
      // Passport page already owns that error state).
      setPassport(null);
    } finally {
      setIsLoadingPassport(false);
    }
  }, [user.userId]);

  useEffect(() => {
    loadPassport();
  }, [loadPassport]);

  const hasPassport = !!passport;
  const hasEmergencyContact = !!passport?.emergency_contact_phone;

  if (isMobile) {
    const tiles = [
      { to: ROUTES.REMINDERS, icon: Bell, label: "Reminders" },
      { to: ROUTES.DRUG_INTERACTIONS, icon: Pill, label: "Medicines" },
      { to: ROUTES.CAREGIVERS, icon: Users, label: "Caregivers" },
      { to: ROUTES.SOS, icon: Siren, label: "Emergency SOS", danger: true },
    ];
    return (
      <div className="space-y-5">
        <div className="rounded-[var(--radius-card)] bg-primary p-5 text-white">
          <p className="text-sm text-[var(--color-primary-light)]">Hi, {firstName}</p>
          <h1 className="mt-1 font-display text-2xl font-medium leading-tight">
            How are you feeling today?
          </h1>
          <Button asChild size="lg" className="mt-4 w-full bg-white text-primary hover:bg-primary-light">
            <Link to={ROUTES.SYMPTOM_ANALYSIS}>
              Check my symptoms <ArrowRight className="size-4" />
            </Link>
          </Button>
        </div>

        {isLoadingPassport ? (
          <div className="h-16 animate-pulse rounded-[var(--radius-card)] bg-border" />
        ) : hasPassport ? (
          <div className="flex items-center justify-between gap-3 rounded-[var(--radius-card)] border border-border bg-surface px-4 py-3">
            <div className="flex items-center gap-2 text-base text-ink">
              <Droplet className="size-5 text-danger" />
              <span className="font-medium">
                {passport.blood_group && passport.blood_group !== "UNKNOWN" ? passport.blood_group : "Blood group not set"}
              </span>
            </div>
            <div className="flex items-center gap-2 text-base text-ink">
              <Phone className="size-5 text-primary" />
              <span className="font-medium">
                {hasEmergencyContact ? "Contact saved" : "No emergency contact"}
              </span>
            </div>
          </div>
        ) : (
          <Link
            to={ROUTES.PASSPORT}
            className="flex items-center gap-3 rounded-[var(--radius-card)] border border-dashed border-border bg-surface p-4"
          >
            <span className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-primary-light text-primary-dark">
              <BookHeart className="size-6" />
            </span>
            <span className="min-w-0 flex-1">
              <span className="block text-base font-medium text-ink">Set up your Health Passport</span>
              <span className="block text-sm text-ink-soft">Takes a minute. Ready for emergencies.</span>
            </span>
            <ArrowRight className="size-5 text-ink-faint" />
          </Link>
        )}

        <div className="grid grid-cols-2 gap-3">
          {tiles.map(({ to, icon: Icon, label, danger }) => (
            <Link
              key={to}
              to={to}
              className="flex items-center gap-3 rounded-[var(--radius-card)] border border-border bg-surface p-4 active:bg-[var(--color-mist)]"
            >
              <span
                className={`flex size-10 shrink-0 items-center justify-center rounded-xl ${
                  danger ? "bg-danger-light text-danger" : "bg-[var(--color-mist)] text-ink-soft"
                }`}
              >
                <Icon className="size-5" />
              </span>
              <span className="text-base font-medium text-ink">{label}</span>
            </Link>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Hero */}
      <div className="relative overflow-hidden rounded-[var(--radius-card)] bg-primary p-8 text-white sm:p-10">
        <div className="relative z-10 max-w-lg">
          <p className="text-sm font-medium text-[var(--color-primary-light)]">
            Good to see you, {firstName}
          </p>
          <h1 className="mt-2 font-display text-2xl font-medium leading-tight sm:text-3xl">
            How are you feeling today?
          </h1>
          <p className="mt-2 text-sm text-[var(--color-primary-light)]">
            Describe your symptoms and get an instant AI-powered read on what might be
            going on — plus clear next steps.
          </p>
          <Button asChild variant="default" size="lg" className="mt-6 bg-white text-primary hover:bg-primary-light">
            <Link to={ROUTES.SYMPTOM_ANALYSIS}>
              Start symptom analysis
              <ArrowRight className="size-4" />
            </Link>
          </Button>
        </div>
        <PulseLine className="absolute inset-x-0 bottom-0 w-full opacity-30" color="white" />
      </div>

      {/* Stat row - every value here comes straight from the Health
          Passport; nothing is fabricated to fill space. */}
      <div className="grid gap-3 sm:grid-cols-3">
        {isLoadingPassport ? (
          Array.from({ length: 3 }).map((_, i) => (
            <div key={i} className="h-[68px] animate-pulse rounded-[var(--radius-card)] bg-border" />
          ))
        ) : (
          <>
            <StatCard
              label="Health Passport"
              value={hasPassport ? "Complete" : "Not set up"}
              icon={ShieldCheck}
              tone={hasPassport ? "good" : "neutral"}
            />
            <StatCard
              label="Blood group"
              value={hasPassport && passport.blood_group !== "UNKNOWN" ? passport.blood_group : "Not set"}
              icon={Droplet}
            />
            <StatCard
              label="Emergency contact"
              value={hasEmergencyContact ? "On file" : "Missing"}
              icon={Phone}
              tone={hasEmergencyContact ? "good" : "neutral"}
            />
          </>
        )}
      </div>

      {/* Feature grid */}
      <div>
        <h2 className="mb-3 font-display text-sm font-semibold uppercase tracking-wide text-ink-faint">
          Quick actions
        </h2>
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          <FeatureCard
            to={ROUTES.SYMPTOM_ANALYSIS}
            icon={Stethoscope}
            title="AI Symptom Analysis"
            description="Enter what you're experiencing and get an AI-generated assessment in seconds."
            accent="primary"
          />
          <FeatureCard
            to={ROUTES.PASSPORT}
            icon={BookHeart}
            title="Health Passport"
            description="Your allergies, conditions, and medications — stored, editable, and ready to share."
            accent="success"
          />
          <FeatureCard
            to={ROUTES.HISTORY}
            icon={Clock}
            title="History"
            description="Every past analysis, with trends and severity over time."
            accent="neutral"
          />
          <FeatureCard
            to={ROUTES.REMINDERS}
            icon={Bell}
            title="Reminders"
            description="Medication and follow-up reminders, one-time or recurring."
            accent="warning"
          />
          <FeatureCard
            to={ROUTES.DRUG_INTERACTIONS}
            icon={Pill}
            title="Drug Interactions"
            description="Check your medications against well-known, well-documented interactions."
            accent="warning"
          />
          <FeatureCard
            to={ROUTES.CAREGIVERS}
            icon={Users}
            title="Caregivers & Family"
            description="Give a trusted person read-only access, or manage reminders for someone else."
            accent="primary"
          />
          <FeatureCard
            to={ROUTES.SOS}
            icon={Siren}
            title="Emergency SOS"
            description="One tap to surface your critical health info when every second counts."
            accent="danger"
          />
        </div>
      </div>
    </div>
  );
}
