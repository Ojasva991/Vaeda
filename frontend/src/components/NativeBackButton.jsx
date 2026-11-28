import { useEffect } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { Capacitor } from "@capacitor/core";
import { App as CapApp } from "@capacitor/app";
import { ROUTES } from "@/constants/routes";

// On these screens the Android back button leaves the app.
const EXIT_ROUTES = new Set([ROUTES.SPLASH, ROUTES.LOGIN, ROUTES.DASHBOARD]);

/** Makes the Android back button go to the previous screen. Renders nothing. */
export function NativeBackButton() {
  const navigate = useNavigate();
  const { pathname } = useLocation();

  useEffect(() => {
    if (!Capacitor.isNativePlatform()) return undefined;
    let cancelled = false;
    let handle = null;

    CapApp.addListener("backButton", () => {
      const canGoBack = (window.history.state?.idx ?? 0) > 0;
      if (EXIT_ROUTES.has(pathname) || !canGoBack) {
        CapApp.exitApp();
      } else {
        navigate(-1);
      }
    }).then((h) => {
      if (cancelled) h.remove();
      else handle = h;
    });

    return () => {
      cancelled = true;
      handle?.remove();
    };
  }, [pathname, navigate]);

  return null;
}
