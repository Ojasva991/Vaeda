import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { RATIONALES, answerRationale, subscribeRationale } from "@/lib/permissionRationale";

/** Renders the "why we need this permission" sheet. Mount once, near the app root. */
export function PermissionRationaleHost() {
  const [kind, setKind] = useState(null);

  useEffect(() => subscribeRationale(setKind), []);

  if (!kind) return null;
  const { title, body } = RATIONALES[kind];

  return (
    <div
      className="fixed inset-0 z-[60] flex items-end justify-center bg-black/50 p-4 sm:items-center"
      role="dialog"
      aria-modal="true"
      aria-label={title}
    >
      <div className="w-full max-w-md space-y-4 rounded-[var(--radius-card)] bg-surface p-5 shadow-xl">
        <h2 className="font-display text-xl font-medium text-ink">{title}</h2>
        <p className="text-base text-ink-soft">{body}</p>
        <div className="flex gap-3">
          <Button type="button" variant="outline" className="flex-1" onClick={() => answerRationale(false)}>
            Not now
          </Button>
          <Button type="button" className="flex-1" onClick={() => answerRationale(true)}>
            Continue
          </Button>
        </div>
      </div>
    </div>
  );
}
