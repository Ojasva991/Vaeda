/**
 * Direct (phone/browser -> OpenStreetMap Overpass) hospital search.
 *
 * Why this exists: the normal search goes through our server on Render, and
 * the free public Overpass servers often refuse requests from shared hosting
 * addresses. A person's own phone is almost never blocked, so SOS tries this
 * second. Same query and same result shape as the server version
 * (app/emergency/hospital_lookup.py).
 */
const ENDPOINTS = [
  "https://overpass-api.de/api/interpreter",
  "https://overpass.private.coffee/api/interpreter",
  "https://overpass.kumi.systems/api/interpreter",
];
const PER_ENDPOINT_TIMEOUT_MS = 12000;

function haversineKm(lat1, lon1, lat2, lon2) {
  const toRad = (d) => (d * Math.PI) / 180;
  const dPhi = toRad(lat2 - lat1);
  const dLambda = toRad(lon2 - lon1);
  const a =
    Math.sin(dPhi / 2) ** 2 +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLambda / 2) ** 2;
  return 2 * 6371 * Math.asin(Math.min(1, Math.sqrt(a)));
}

function buildQuery(lat, lon, radiusKm) {
  const r = Math.round(radiusKm * 1000);
  const around = `(around:${r},${lat},${lon})`;
  return `[out:json][timeout:20];(
    node["amenity"="hospital"]${around};way["amenity"="hospital"]${around};relation["amenity"="hospital"]${around};
    node["healthcare"="hospital"]${around};way["healthcare"="hospital"]${around};relation["healthcare"="hospital"]${around};
  );out tags center;`;
}

async function queryEndpoint(url, query) {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), PER_ENDPOINT_TIMEOUT_MS);
  try {
    const response = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: `data=${encodeURIComponent(query)}`,
      signal: controller.signal,
    });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    return await response.json();
  } finally {
    clearTimeout(timer);
  }
}

function toHospital(element, lat, lon) {
  const tags = element.tags ?? {};
  const pLat = element.lat ?? element.center?.lat;
  const pLon = element.lon ?? element.center?.lon;
  if (pLat == null || pLon == null) return null;
  const addressParts = [
    tags["addr:housenumber"],
    tags["addr:street"],
    tags["addr:city"] || tags["addr:suburb"],
  ].filter(Boolean);
  return {
    name: tags.name || tags["name:en"] || "Hospital (name not mapped)",
    latitude: pLat,
    longitude: pLon,
    distance_km: Math.round(haversineKm(lat, lon, pLat, pLon) * 10) / 10,
    address: addressParts.length ? addressParts.join(", ") : null,
    phone: tags.phone || tags["contact:phone"] || null,
  };
}

/** Returns hospitals sorted by distance. Throws if every mirror fails. */
export async function fetchHospitalsDirect(lat, lon, { radiusKm = 8, limit = 10 } = {}) {
  const query = buildQuery(lat, lon, radiusKm);
  let lastError = null;
  for (const url of ENDPOINTS) {
    try {
      const data = await queryEndpoint(url, query);
      return (data.elements ?? [])
        .map((el) => toHospital(el, lat, lon))
        .filter(Boolean)
        .sort((a, b) => a.distance_km - b.distance_km)
        .slice(0, limit);
    } catch (err) {
      lastError = err;
    }
  }
  throw lastError ?? new Error("Hospital search failed");
}
