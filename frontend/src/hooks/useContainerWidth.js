import { useEffect, useRef, useState } from "react";

/**
 * Measures the width of the element the returned ref is attached to, and
 * updates when it changes (rotation, window resize). Lets SVG charts draw
 * at their real size instead of being shrunk from a fixed 640px canvas,
 * which made their text unreadably small on phones.
 */
export function useContainerWidth(defaultWidth = 640) {
  const ref = useRef(null);
  const [width, setWidth] = useState(defaultWidth);

  useEffect(() => {
    const el = ref.current;
    if (!el) return undefined;

    const update = () => {
      const w = Math.round(el.getBoundingClientRect().width);
      if (w > 0) setWidth(w);
    };
    update();

    if (typeof ResizeObserver === "undefined") {
      window.addEventListener("resize", update);
      return () => window.removeEventListener("resize", update);
    }
    const observer = new ResizeObserver(update);
    observer.observe(el);
    return () => observer.disconnect();
  }, []);

  return [ref, width];
}
