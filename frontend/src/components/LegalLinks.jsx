import { Link } from "react-router-dom";
import { ROUTES } from "@/constants/routes";

/**
 * Small "Terms of Use - Privacy Policy" link row. Put it where people can
 * always find it, e.g. at the bottom of the sidebar or the login page.
 */
export function LegalLinks({ className = "" }) {
  return (
    <nav aria-label="Legal" className={`flex flex-wrap gap-x-4 gap-y-1 text-sm ${className}`}>
      <Link to={ROUTES.TERMS} className="underline underline-offset-2 hover:opacity-80">
        Terms of Use
      </Link>
      <Link to={ROUTES.PRIVACY} className="underline underline-offset-2 hover:opacity-80">
        Privacy Policy
      </Link>
    </nav>
  );
}
