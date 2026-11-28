import { useNavigate } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ROUTES } from "@/constants/routes";

export function LegalPage({ title, version, children }) {
  const navigate = useNavigate();
  const canGoBack = (window.history.state?.idx ?? 0) > 0;
  return (
    <div className="mx-auto max-w-2xl space-y-5 p-4 pb-12">
      <Button
        type="button"
        variant="outline"
        onClick={() => (canGoBack ? navigate(-1) : navigate(ROUTES.SPLASH))}
      >
        <ArrowLeft className="size-4" /> Back
      </Button>
      <div>
        <h1 className="font-display text-3xl font-medium text-ink">{title}</h1>
        <p className="mt-1 text-sm text-ink-faint">Version {version}</p>
      </div>
      <div className="space-y-5 text-base text-ink-soft">{children}</div>
    </div>
  );
}

export function Section({ heading, children }) {
  return (
    <section className="space-y-2">
      <h2 className="text-lg font-medium text-ink">{heading}</h2>
      {children}
    </section>
  );
}
