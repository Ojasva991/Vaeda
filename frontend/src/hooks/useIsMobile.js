import { useEffect, useState } from "react";

// Same breakpoint where the desktop sidebar disappears (Tailwind "lg").
const QUERY = "(max-width: 1023px)";

/** True on phones and small tablets: the app then uses the compact top bar + bottom tabs. */
export function useIsMobile() {
  const [isMobile, setIsMobile] = useState(
    () => typeof window !== "undefined" && window.matchMedia(QUERY).matches
  );

  useEffect(() => {
    const mq = window.matchMedia(QUERY);
    const update = () => setIsMobile(mq.matches);
    update();
    mq.addEventListener("change", update);
    return () => mq.removeEventListener("change", update);
  }, []);

  return isMobile;
}
