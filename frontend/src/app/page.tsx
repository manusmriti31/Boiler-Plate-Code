/**
 * Home Page
 * =========
 * The single-page voice assistant interface.
 *
 * Layout:
 *  - Centred VoiceOrb as the hero element.
 *  - TranscriptOverlay below the orb for text feedback.
 *  - Subtle header with the app name.
 *
 * Flow:
 *  1. User clicks the orb → recording starts (LISTENING).
 *  2. User clicks again  → recording stops, audio sent to backend (PROCESSING).
 *  3. Backend returns transcript + response + TTS audio (SPEAKING).
 *  4. Audio plays, then returns to IDLE.
 */

"use client";

import { useState, useEffect, useCallback, useRef } from "react";
import VoiceOrb, { type OrbState } from "@/components/VoiceOrb";
import TranscriptOverlay from "@/components/TranscriptOverlay";
import { useAudioRecorder } from "@/hooks/useAudioRecorder";
import { sendAudioToAgent, getAudioUrl } from "@/lib/api";

export default function Home() {
  // ---------------------------------------------------------------
  // State
  // ---------------------------------------------------------------
  const [orbState, setOrbState] = useState<OrbState>("idle");
  const [userText, setUserText] = useState("");
  const [assistantText, setAssistantText] = useState("");
  const [error, setError] = useState<string | null>(null);

  const audioPlayerRef = useRef<HTMLAudioElement | null>(null);

  const {
    isRecording,
    audioBlob,
    startRecording,
    stopRecording,
    reset: resetRecorder,
    error: recorderError,
  } = useAudioRecorder();

  // ---------------------------------------------------------------
  // Handle Orb Click
  // ---------------------------------------------------------------
  const handleOrbClick = useCallback(() => {
    if (orbState === "processing" || orbState === "speaking") return;

    if (isRecording) {
      // Stop recording → will trigger the audioBlob effect.
      stopRecording();
    } else {
      // Start recording.
      setUserText("");
      setAssistantText("");
      setError(null);
      startRecording();
      setOrbState("listening");
    }
  }, [orbState, isRecording, startRecording, stopRecording]);

  // ---------------------------------------------------------------
  // Process recorded audio when blob becomes available.
  // ---------------------------------------------------------------
  useEffect(() => {
    if (!audioBlob) return;

    const processAudio = async () => {
      setOrbState("processing");

      try {
        const response = await sendAudioToAgent(audioBlob);

        setUserText(response.transcript);
        setAssistantText(response.response_text);

        // Play TTS audio if available.
        if (response.audio_url) {
          setOrbState("speaking");
          const fullUrl = getAudioUrl(response.audio_url);

          const player = new Audio(fullUrl);
          audioPlayerRef.current = player;

          player.onended = () => {
            setOrbState("idle");
            audioPlayerRef.current = null;
          };

          player.onerror = () => {
            console.warn("TTS audio playback failed, falling back to idle.");
            setOrbState("idle");
            audioPlayerRef.current = null;
          };

          await player.play().catch(() => {
            // Autoplay blocked — just show the text.
            setOrbState("idle");
          });
        } else {
          setOrbState("idle");
        }
      } catch (err: any) {
        console.error("Agent error:", err);
        setError(err.message || "Something went wrong.");
        setAssistantText("Sorry, something went wrong. Please try again.");
        setOrbState("idle");
      } finally {
        resetRecorder();
      }
    };

    processAudio();
  }, [audioBlob, resetRecorder]);

  // ---------------------------------------------------------------
  // Show recorder errors
  // ---------------------------------------------------------------
  useEffect(() => {
    if (recorderError) {
      setError(recorderError);
      setOrbState("idle");
    }
  }, [recorderError]);

  // ---------------------------------------------------------------
  // Render
  // ---------------------------------------------------------------
  return (
    <main
      className="relative flex flex-col items-center justify-center h-screen select-none"
      style={{ background: "var(--bg-primary)" }}
    >
      {/* ---------- Background Gradient ---------- */}
      <div
        className="absolute inset-0 pointer-events-none"
        style={{
          background:
            "radial-gradient(ellipse 60% 50% at 50% 40%, rgba(99,102,241,0.08) 0%, transparent 70%)",
        }}
      />

      {/* ---------- Header ---------- */}
      <header className="absolute top-0 left-0 right-0 flex items-center justify-center py-6 z-10">
        <h1
          className="text-lg font-semibold tracking-wide"
          style={{ color: "var(--text-secondary)" }}
        >
          Personal Assistant
        </h1>
      </header>

      {/* ---------- Main Content — Orb & Transcript ---------- */}
      <div className="flex flex-col items-center gap-10 z-10">
        <VoiceOrb
          state={orbState}
          onClick={handleOrbClick}
          disabled={orbState === "processing"}
        />

        <TranscriptOverlay
          userText={userText}
          assistantText={assistantText}
          isLoading={orbState === "processing"}
        />
      </div>

      {/* ---------- Error Toast ---------- */}
      {error && (
        <div
          className="absolute bottom-8 left-1/2 -translate-x-1/2 glass rounded-xl px-5 py-3
                     text-sm animate-fade-in-up z-20"
          style={{ color: "var(--error)" }}
        >
          {error}
        </div>
      )}

      {/* ---------- Footer ---------- */}
      <footer
        className="absolute bottom-4 text-xs"
        style={{ color: "var(--text-muted)" }}
      >
        Powered by NVIDIA Build &middot; LangGraph
      </footer>
    </main>
  );
}
