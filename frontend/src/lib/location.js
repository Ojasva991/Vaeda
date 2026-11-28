import { Capacitor } from "@capacitor/core";
import { Geolocation } from "@capacitor/geolocation";
import { askRationale } from "@/lib/permissionRationale";

/**
 * One place to get the user's position, on the website AND in the Android app.
 * - Android app: uses the native Capacitor Geolocation plugin (asks for the
 *   phone's location permission properly).
 * - Browser/PWA: uses navigator.geolocation as before.
 * Errors always carry `kind`: "denied" | "unavailable".
 */
export class LocationError extends Error {
  constructor(kind, message) {
    super(message);
    this.kind = kind;
  }
}

export function isLocationSupported() {
  return Capacitor.isNativePlatform() || (typeof navigator !== "undefined" && "geolocation" in navigator);
}

export async function getCurrentCoords({ timeoutMs = 10000 } = {}) {
  if (Capacitor.isNativePlatform()) {
    try {
      let perm = await Geolocation.checkPermissions();
      const granted = (p) => p.location === "granted" || p.coarseLocation === "granted";
      if (!granted(perm)) {
        if (!(await askRationale("location"))) {
          throw new LocationError("denied", "Location permission was not allowed.");
        }
        perm = await Geolocation.requestPermissions({ permissions: ["location"] });
      }
      if (!granted(perm)) {
        throw new LocationError("denied", "Location permission was denied.");
      }
      const pos = await Geolocation.getCurrentPosition({
        enableHighAccuracy: true,
        timeout: timeoutMs,
      });
      return { latitude: pos.coords.latitude, longitude: pos.coords.longitude };
    } catch (err) {
      if (err instanceof LocationError) throw err;
      throw new LocationError("unavailable", "Couldn't get your location.");
    }
  }

  return new Promise((resolve, reject) => {
    navigator.geolocation.getCurrentPosition(
      (position) =>
        resolve({ latitude: position.coords.latitude, longitude: position.coords.longitude }),
      (geoError) =>
        reject(
          new LocationError(
            geoError.code === geoError.PERMISSION_DENIED ? "denied" : "unavailable",
            geoError.message
          )
        ),
      { enableHighAccuracy: true, timeout: timeoutMs }
    );
  });
}
