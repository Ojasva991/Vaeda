import { useEffect, useState, useCallback } from "react";
import { Link } from "react-router-dom";
import { QRCodeSVG } from "qrcode.react";
import {
  Phone,
  ShieldAlert,
  Droplet,
  Pill,
  HeartPulse,
  RefreshCcw,
  QrCode,
  MapPin,
  Navigation,
  LocateFixed,
  ExternalLink,
  WifiOff,
  Share2,
  ChevronDown,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog";
import { SosInfoSkeleton } from "@/components/sos/SosInfoSkeleton";
import { useAuth } from "@/context/AuthContext";
import { getPassport } from "@/api/passport";
import { getNearbyHospitals } from "@/api/emergency";
import { fetchHospitalsDirect } from "@/lib/hospitals";
import { useOnlineStatus } from "@/hooks/useOnlineStatus";
import { getCurrentCoords, isLocationSupported } from "@/lib/location";
import { ROUTES } from "@/constants/routes";

const EMERGENCY_NUMBER = "112"; // India's unified emergency number

/**
 * Plain-text emergency card, encoded directly into the QR code itself -
 * deliberately NOT a link to a backend page. Anyone's phone camera can read it
 * with no app, no login, and no public endpoint exposing private medical data.
 */
function buildEmergencyCardText(passport) {
  const lines = [
    "EMERGENCY MEDICAL INFO",
    `Name: ${passport.name}`,
    `Age: ${passport.age}  Gender: ${passport.gender}  Blood Group: ${passport.blood_group}`,
    `Allergies: ${passport.allergies?.trim() || "None recorded"}`,
    `Chronic Conditions: ${passport.chronic_diseases?.trim() || "None recorded"}`,
    `Medications: ${passport.medications?.trim() || "None recorded"}`,
    `Emergency Contact: ${passport.emergency_contact_name} - ${passport.emergency_contact_phone}`,
  ];
  return lines.join("\n");
}

export default function SOS() {
  const { user } = useAuth();
  const isOnline = useOnlineStatus();
  const [passport, setPassport] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [qrOpen, setQrOpen] = useState(false);

  // idle | locating | loading | error | done
  const [hospitalState, setHospitalState] = useState("idle");
  const [hospitals, setHospitals] = useState([]);
  const [hospitalError, setHospitalError] = useState(null);
  const [lastCoords, setLastCoords] = useState(null); // { lat, lon }

  const [shareBusy, setShareBusy] = useState(false);
  const [shareError, setShareError] = useState(null);

  const findNearbyHospitals = useCallback(async () => {
    if (!isOnline) {
      setHospitalState("error");
      setHospitalError("You're offline. Hospital search needs internet. The call buttons above still work.");
      return;
    }
    if (!isLocationSupported()) {
      setHospitalState("error");
      setHospitalError("Location isn't available on this device or browser.");
      return;
    }
    setHospitalState("locating");
    setHospitalError(null);

    let coords;
    try {
      coords = await getCurrentCoords({ timeoutMs: 10000 });
    } catch (geoError) {
      setHospitalState("error");
      setHospitalError(
        geoError.kind === "denied"
          ? "Location permission was denied. Allow location for Vaeda in your phone settings."
          : "Couldn't get your location. Please try again."
      );
      return;
    }
    const { latitude, longitude } = coords;
    setLastCoords({ lat: latitude, lon: longitude });
    setHospitalState("loading");

    // 1) our server  2) straight from this device to OpenStreetMap (servers on shared
    // hosting are often blocked by the free map servers, a phone usually is not).
    try {
      setHospitals(await getNearbyHospitals(latitude, longitude));
      setHospitalState("done");
      return;
    } catch {
      // fall through to the direct search
    }
    try {
      setHospitals(await fetchHospitalsDirect(latitude, longitude));
      setHospitalState("done");
    } catch {
      setHospitalState("error");
      setHospitalError("Couldn't load the hospital list. Use the Google Maps button below.");
    }
  }, [isOnline]);

  async function shareLocation() {
    setShareBusy(true);
    setShareError(null);
    try {
      let coords = lastCoords ? { latitude: lastCoords.lat, longitude: lastCoords.lon } : null;
      if (!coords) {
        coords = await getCurrentCoords({ timeoutMs: 10000 });
        setLastCoords({ lat: coords.latitude, lon: coords.longitude });
      }
      const link = `https://www.google.com/maps?q=${coords.latitude},${coords.longitude}`;
      const text = `I need help. My location: ${link}`;
      try {
        if (navigator.share) {
          await navigator.share({ text });
        } else {
          throw new Error("no share");
        }
      } catch (shareErr) {
        if (shareErr?.name === "AbortError") return; // person closed the share sheet
        window.open(`https://wa.me/?text=${encodeURIComponent(text)}`, "_blank");
      }
    } catch (err) {
      setShareError(
        err?.kind === "denied"
          ? "Location permission was denied. Allow it in your phone settings."
          : "Couldn't get your location. Please try again."
      );
    } finally {
      setShareBusy(false);
    }
  }

  // A plain link: no server, no key, cannot fail the way the lookup above can.
  const googleMapsHospitalsUrl = lastCoords
    ? `https://www.google.com/maps/search/hospitals/@${lastCoords.lat},${lastCoords.lon},14z`
    : "https://www.google.com/maps/search/hospitals+near+me";

  const load = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      setPassport(await getPassport(user.userId));
    } catch (err) {
      if (err.status === 404) setPassport(null);
      else setError(err);
    } finally {
      setIsLoading(false);
    }
  }, [user.userId]);

  useEffect(() => {
    load();
  }, [load]);

  const searching = hospitalState === "locating" || hospitalState === "loading";

  return (
    <div className="mx-auto max-w-xl space-y-4">
      {!isOnline && (
        <div className="flex items-center gap-2 rounded-[var(--radius-control)] bg-warning-light px-3 py-2.5 text-sm text-warning">
          <WifiOff className="size-4 shrink-0" />
          You're offline. Calls and your saved info still work; hospital search needs internet.
        </div>
      )}

      {/* 1. Call for help */}
      <section className="space-y-3 rounded-[var(--radius-card)] bg-danger p-4 text-white">
        <p className="text-base font-medium">If this is life-threatening, call now.</p>
        <Button
          asChild
          size="lg"
          className="h-16 w-full bg-white text-xl font-bold text-danger hover:bg-danger-light"
        >
          <a href={`tel:${EMERGENCY_NUMBER}`}>
            <Phone className="size-6" /> Call {EMERGENCY_NUMBER}
          </a>
        </Button>
        {passport?.emergency_contact_phone && (
          <Button
            asChild
            size="lg"
            variant="outline"
            className="h-14 w-full border-white/50 bg-transparent text-base text-white hover:bg-white/10"
          >
            <a href={`tel:${passport.emergency_contact_phone}`}>
              <Phone className="size-5" /> Call {passport.emergency_contact_name || "emergency contact"}
            </a>
          </Button>
        )}
        <Button
          type="button"
          size="lg"
          variant="outline"
          onClick={shareLocation}
          disabled={shareBusy}
          className="h-14 w-full border-white/50 bg-transparent text-base text-white hover:bg-white/10"
        >
          <Share2 className="size-5" /> {shareBusy ? "Getting location..." : "Share my location"}
        </Button>
        {shareError && <p className="text-sm text-red-100">{shareError}</p>}
      </section>

      {/* 2. Nearby hospitals */}
      <section className="space-y-3 rounded-[var(--radius-card)] border border-border bg-surface p-4">
        <div className="flex items-center gap-2">
          <MapPin className="size-5 text-primary" />
          <h2 className="font-display text-lg font-medium text-ink">Nearby hospitals</h2>
        </div>

        {hospitalState !== "done" && (
          <Button
            type="button"
            size="lg"
            className="h-14 w-full text-base"
            onClick={findNearbyHospitals}
            disabled={searching}
          >
            <LocateFixed className="size-5" />
            {hospitalState === "locating"
              ? "Getting your location..."
              : hospitalState === "loading"
                ? "Searching..."
                : "Find hospitals near me"}
          </Button>
        )}

        {hospitalState === "error" && <p className="text-sm text-danger">{hospitalError}</p>}

        {hospitalState === "done" && hospitals.length === 0 && (
          <p className="text-sm text-ink-soft">No hospitals found in our map data nearby. Try Google Maps below.</p>
        )}

        {hospitalState === "done" && hospitals.length > 0 && (
          <ul className="space-y-3">
            {hospitals.map((h, i) => (
              <li key={`${h.name}-${i}`} className="space-y-2 rounded-[var(--radius-control)] border border-border p-3">
                <div>
                  <p className="text-base font-medium text-ink">{h.name}</p>
                  <p className="mt-0.5 text-sm text-ink-soft">
                    {h.distance_km} km away{h.address ? ` · ${h.address}` : ""}
                  </p>
                </div>
                <div className="flex gap-2">
                  <Button asChild className="h-11 flex-1">
                    <a
                      href={`https://www.google.com/maps/dir/?api=1&destination=${h.latitude},${h.longitude}`}
                      target="_blank"
                      rel="noreferrer"
                    >
                      <Navigation className="size-4" /> Directions
                    </a>
                  </Button>
                  {h.phone && (
                    <Button asChild variant="outline" className="h-11 flex-1">
                      <a href={`tel:${h.phone}`}>
                        <Phone className="size-4" /> Call
                      </a>
                    </Button>
                  )}
                </div>
              </li>
            ))}
          </ul>
        )}

        {hospitalState === "done" && (
          <Button type="button" variant="ghost" onClick={findNearbyHospitals} className="w-full">
            <RefreshCcw className="size-4" /> Search again
          </Button>
        )}

        <Button asChild variant="outline" className="h-12 w-full">
          <a href={googleMapsHospitalsUrl} target="_blank" rel="noreferrer">
            <ExternalLink className="size-4" /> Open hospitals in Google Maps
          </a>
        </Button>
      </section>

      {/* 3. Medical info for responders */}
      <details className="group rounded-[var(--radius-card)] border border-border bg-surface">
        <summary className="flex cursor-pointer list-none items-center justify-between gap-3 p-4">
          <span>
            <span className="block font-display text-lg font-medium text-ink">Your medical info</span>
            <span className="block text-sm text-ink-soft">Show this to first responders</span>
          </span>
          <ChevronDown className="size-5 shrink-0 text-ink-faint transition-transform group-open:rotate-180" />
        </summary>

        <div className="border-t border-border p-4">
          {isLoading && <SosInfoSkeleton />}

          {error && (
            <div className="rounded-[var(--radius-control)] bg-danger-light px-4 py-3 text-sm text-danger">
              {error.message}
              <Button variant="link" className="ml-1 h-auto p-0 text-danger" onClick={load}>
                Retry
              </Button>
            </div>
          )}

          {!isLoading && !error && !passport && (
            <div className="space-y-3 text-center">
              <p className="text-sm text-ink-soft">
                No health passport yet. Add one so responders have what they need.
              </p>
              <Button asChild>
                <Link to={ROUTES.PASSPORT}>Create health passport</Link>
              </Button>
            </div>
          )}

          {!isLoading && passport && (
            <div className="space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div>
                  <p className="font-display text-lg font-bold text-ink">{passport.name}</p>
                  <p className="text-sm text-ink-soft">{passport.age ? `${passport.age} yrs` : ""}</p>
                </div>
                {passport.blood_group && passport.blood_group !== "UNKNOWN" && (
                  <span className="flex items-center gap-1.5 rounded-full bg-danger-light px-3 py-1.5 text-base font-bold text-danger">
                    <Droplet className="size-4" /> {passport.blood_group}
                  </span>
                )}
              </div>
              <InfoBlock icon={ShieldAlert} label="Allergies" value={passport.allergies} emptyText="No known allergies recorded" />
              <InfoBlock icon={HeartPulse} label="Chronic conditions" value={passport.chronic_diseases} emptyText="None recorded" />
              <InfoBlock icon={Pill} label="Current medications" value={passport.medications} emptyText="None recorded" />
              <Button variant="outline" className="w-full" onClick={() => setQrOpen(true)}>
                <QrCode className="size-4" /> Show QR code
              </Button>
            </div>
          )}
        </div>
      </details>

      {passport && (
        <Dialog open={qrOpen} onOpenChange={setQrOpen}>
          <DialogContent>
            <DialogHeader>
              <DialogTitle>Scan for emergency info</DialogTitle>
              <DialogDescription>
                Any phone camera can scan this - no app or login needed. The info is encoded directly
                in the code itself, not a link, so it still works offline.
              </DialogDescription>
            </DialogHeader>
            <div className="flex flex-col items-center gap-4 py-2">
              <div className="rounded-[var(--radius-card)] border border-border bg-white p-4">
                <QRCodeSVG value={buildEmergencyCardText(passport)} size={220} level="M" />
              </div>
              <p className="text-center text-sm text-ink-faint">
                Contains: name, age, blood group, allergies, conditions, medications, and emergency contact.
              </p>
            </div>
          </DialogContent>
        </Dialog>
      )}
    </div>
  );
}

function InfoBlock({ icon: Icon, label, value, emptyText }) {
  return (
    <div>
      <p className="flex items-center gap-1.5 text-sm font-semibold uppercase tracking-wide text-ink-faint">
        <Icon className="size-4" /> {label}
      </p>
      <p className="mt-1 text-base text-ink">
        {value?.trim() ? value : <span className="text-ink-faint">{emptyText}</span>}
      </p>
    </div>
  );
}
