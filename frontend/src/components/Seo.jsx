import { useEffect } from "react";
import { useLocation } from "react-router-dom";
import { ROUTES } from "@/constants/routes";
import { trackEvent } from "@/lib/analytics";

const DEFAULT_DESCRIPTION =
  "Instant AI symptom analysis and a portable health passport.";

const PAGE_META = {
  [ROUTES.SPLASH]: {
    title: "Vaeda",
    description: DEFAULT_DESCRIPTION,
  },
  [ROUTES.LOGIN]: {
    title: "Login",
    description: "Sign in to your Vaeda health account.",
  },
  [ROUTES.SIGNUP]: {
    title: "Create Account",
    description: "Create a Vaeda account for symptom analysis and health passport storage.",
  },
  [ROUTES.DASHBOARD]: {
    title: "Dashboard",
    description: "Access symptom analysis, health history, reminders, and emergency tools.",
  },
  [ROUTES.SYMPTOM_ANALYSIS]: {
    title: "Symptom Analysis",
    description: "Review symptoms and receive AI-assisted health guidance.",
  },
  [ROUTES.ANALYSIS_RESULT]: {
    title: "Analysis Result",
    description: "Review your Vaeda symptom analysis result.",
  },
  [ROUTES.PASSPORT]: {
    title: "Health Passport",
    description: "Manage portable emergency health information.",
  },
  [ROUTES.HISTORY]: {
    title: "Analysis History",
    description: "Review your previously saved symptom analyses.",
  },
  [ROUTES.REMINDERS]: {
    title: "Reminders",
    description: "Manage health and medication reminders.",
  },
  [ROUTES.DRUG_INTERACTIONS]: {
    title: "Medicine Checker",
    description: "Check medicines for known interactions.",
  },
  [ROUTES.CAREGIVERS]: {
    title: "Caregivers",
    description: "Manage caregiver and family access.",
  },
  [ROUTES.ADMIN_ANALYTICS]: {
    title: "Admin Analytics",
    description: "Review Vaeda administration analytics.",
  },
  [ROUTES.SOS]: {
    title: "Emergency SOS",
    description: "Find nearby hospitals and access emergency health information.",
  },
};

function setMeta(name, content) {
  let element = document.head.querySelector(`meta[name="${name}"]`);
  if (!element) {
    element = document.createElement("meta");
    element.setAttribute("name", name);
    document.head.appendChild(element);
  }
  element.setAttribute("content", content);
}

function setProperty(property, content) {
  let element = document.head.querySelector(`meta[property="${property}"]`);
  if (!element) {
    element = document.createElement("meta");
    element.setAttribute("property", property);
    document.head.appendChild(element);
  }
  element.setAttribute("content", content);
}

function setCanonical(url) {
  let element = document.head.querySelector('link[rel="canonical"]');
  if (!element) {
    element = document.createElement("link");
    element.setAttribute("rel", "canonical");
    document.head.appendChild(element);
  }
  element.setAttribute("href", url);
}

function setStructuredData(pathname) {
  let element = document.head.querySelector('script[data-vaeda-seo="structured"]');
  if (!element) {
    element = document.createElement("script");
    element.type = "application/ld+json";
    element.setAttribute("data-vaeda-seo", "structured");
    document.head.appendChild(element);
  }

  const siteUrl = (
    import.meta.env.VITE_SITE_URL ||
    "https://mediassist.perproject0101.workers.dev"
  ).replace(/\/$/, "");
  const names = {
    [ROUTES.SPLASH]: "Vaeda",
    [ROUTES.LOGIN]: "Login",
    [ROUTES.SIGNUP]: "Create Account",
    [ROUTES.DASHBOARD]: "Dashboard",
    [ROUTES.SYMPTOM_ANALYSIS]: "Symptom Analysis",
    [ROUTES.ANALYSIS_RESULT]: "Analysis Result",
    [ROUTES.PASSPORT]: "Health Passport",
    [ROUTES.HISTORY]: "Analysis History",
    [ROUTES.REMINDERS]: "Reminders",
    [ROUTES.DRUG_INTERACTIONS]: "Medicine Checker",
    [ROUTES.CAREGIVERS]: "Caregivers",
    [ROUTES.ADMIN_ANALYTICS]: "Admin Analytics",
    [ROUTES.SOS]: "Emergency SOS",
  };

  const breadcrumbItems = [
    {
      "@type": "ListItem",
      position: 1,
      name: "Vaeda",
      item: `${siteUrl}/`,
    },
  ];
  if (pathname !== "/" && names[pathname]) {
    breadcrumbItems.push({
      "@type": "ListItem",
      position: 2,
      name: names[pathname],
      item: `${siteUrl}${pathname}`,
    });
  }

  element.textContent = JSON.stringify({
    "@context": "https://schema.org",
    "@graph": [
      {
        "@type": "WebApplication",
        name: "Vaeda",
        url: siteUrl,
        applicationCategory: "HealthApplication",
        description: DEFAULT_DESCRIPTION,
      },
      {
        "@type": "BreadcrumbList",
        itemListElement: breadcrumbItems,
      },
    ],
  });
}

export function Seo() {
  const { pathname } = useLocation();

  useEffect(() => {
    const meta = PAGE_META[pathname] ?? {
      title: "Page Not Found",
      description: "The requested Vaeda page could not be found.",
    };
    const title = `${meta.title} | Vaeda`;
    const siteUrl = (
      import.meta.env.VITE_SITE_URL ||
      "https://mediassist.perproject0101.workers.dev"
    ).replace(/\/$/, "");
    const canonicalUrl = `${siteUrl}${pathname === "/" ? "/" : pathname}`;
    const imageUrl = `${siteUrl}/icons/icon-512.webp`;

    document.title = title;
    setMeta("description", meta.description);
    setMeta("robots", pathname === "/" ? "index,follow" : "noindex,nofollow");
    setMeta("twitter:card", "summary");
    setMeta("twitter:title", title);
    setMeta("twitter:description", meta.description);
    setMeta("twitter:image", imageUrl);

    setProperty("og:title", title);
    setProperty("og:description", meta.description);
    setProperty("og:type", "website");
    setProperty("og:url", canonicalUrl);
    setProperty("og:image", imageUrl);
    setProperty("og:site_name", "Vaeda");

    setCanonical(canonicalUrl);
    setStructuredData(pathname);
    trackEvent("page_view", { page_path: pathname });
  }, [pathname]);

  return null;
}
