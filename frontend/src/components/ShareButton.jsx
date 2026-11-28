import { Share2 } from "lucide-react";
import { Button } from "@/components/ui/button";

export function shareCurrentPage() {
  const data = {
    title: document.title,
    text: "View this page on Vaeda",
    url: window.location.href,
  };

  if (navigator.share) {
    return navigator.share(data);
  }

  if (navigator.clipboard?.writeText) {
    return navigator.clipboard.writeText(window.location.href).then(() => true);
  }

  return Promise.resolve(false);
}

export function ShareButton({ className = "" }) {
  const handleShare = async () => {
    try {
      await shareCurrentPage();
    } catch (error) {
      if (error?.name !== "AbortError") {
        console.error("Unable to share Vaeda page", error);
      }
    }
  };

  return (
    <Button
      type="button"
      variant="outline"
      size="sm"
      className={className}
      onClick={handleShare}
      aria-label="Share this page"
    >
      <Share2 className="size-4" />
      <span className="hidden sm:inline">Share</span>
    </Button>
  );
}
