import { useState, useRef, useCallback, useEffect } from "react";
import { Capacitor } from "@capacitor/core";
import { SpeechRecognition } from "@capacitor-community/speech-recognition";
import { askRationale } from "@/lib/permissionRationale";

const isNative = Capacitor.isNativePlatform();

/**
 * Voice input for the symptom box.
 * - Website/PWA: the browser's built-in SpeechRecognition (no backend call).
 * - Android app: the native speech recogniser through the Capacitor plugin
 *   (the browser API does not work inside the Android WebView).
 * Always check `isSupported` before showing a mic button.
 *
 * Usage:
 *   const { isSupported, isListening, error, start, stop } = useVoiceInput({
 *     onResult: (transcript) => setSymptoms((prev) => `${prev} ${transcript}`.trim()),
 *   });
 */
export function useVoiceInput({ onResult, lang = "en-US" } = {}) {
  const [isListening, setIsListening] = useState(false);
  const [error, setError] = useState(null);
  const [nativeAvailable, setNativeAvailable] = useState(false);
  const recognitionRef = useRef(null);

  const SpeechRecognitionCtor =
    !isNative && typeof window !== "undefined"
      ? window.SpeechRecognition || window.webkitSpeechRecognition
      : null;
  const isSupported = isNative ? nativeAvailable : !!SpeechRecognitionCtor;

  useEffect(() => {
    if (!isNative) return undefined;
    let cancelled = false;
    SpeechRecognition.available()
      .then(({ available }) => {
        if (!cancelled) setNativeAvailable(!!available);
      })
      .catch(() => {});
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    return () => {
      if (isNative) {
        SpeechRecognition.stop().catch(() => {});
      } else {
        recognitionRef.current?.stop();
      }
    };
  }, []);

  const startNative = useCallback(async () => {
    setError(null);
    try {
      let perm = await SpeechRecognition.checkPermissions();
      if (perm.speechRecognition !== "granted") {
        if (!(await askRationale("microphone"))) {
          setError("Microphone access wasn't allowed.");
          return;
        }
        perm = await SpeechRecognition.requestPermissions();
      }
      if (perm.speechRecognition !== "granted") {
        setError("Microphone permission was denied. Allow it in your phone's app settings.");
        return;
      }
      setIsListening(true);
      // popup: true uses Android's own "Speak now" window, which works on far more
      // phones than the silent background recogniser did.
      const result = await SpeechRecognition.start({
        language: lang,
        maxResults: 1,
        prompt: "Describe your symptoms",
        popup: true,
        partialResults: false,
      });
      const transcript = result?.matches?.[0];
      if (transcript) onResult?.(transcript);
    } catch (err) {
      const detail = String(err?.message ?? err ?? "").slice(0, 90);
      setError(
        /no match|didn.?t understand|no speech|cancel/i.test(detail) || !detail
          ? "Didn't catch that. Please try again."
          : `Voice input problem: ${detail}`
      );
    } finally {
      setIsListening(false);
    }
  }, [lang, onResult]);

  const startWeb = useCallback(() => {
    if (!SpeechRecognitionCtor) {
      setError("Voice input isn't supported in this browser.");
      return;
    }
    setError(null);
    const recognition = new SpeechRecognitionCtor();
    recognition.lang = lang;
    recognition.interimResults = false;
    recognition.maxAlternatives = 1;

    recognition.onresult = (event) => {
      const transcript = Array.from(event.results)
        .map((r) => r[0].transcript)
        .join(" ");
      onResult?.(transcript);
    };
    recognition.onerror = (event) => {
      setError(
        event.error === "not-allowed"
          ? "Microphone permission was denied."
          : "Couldn't hear that. Please try again."
      );
      setIsListening(false);
    };
    recognition.onend = () => setIsListening(false);

    recognitionRef.current = recognition;
    recognition.start();
    setIsListening(true);
  }, [SpeechRecognitionCtor, lang, onResult]);

  const start = isNative ? startNative : startWeb;

  const stop = useCallback(() => {
    if (isNative) {
      SpeechRecognition.stop().catch(() => {});
    } else {
      recognitionRef.current?.stop();
    }
    setIsListening(false);
  }, []);

  return { isSupported, isListening, error, start, stop };
}
