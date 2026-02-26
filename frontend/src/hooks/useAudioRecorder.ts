/**
 * useAudioRecorder Hook
 * =====================
 * Custom React hook encapsulating the browser's MediaRecorder API.
 * Provides a clean interface for starting/stopping audio recording
 * and accessing the recorded audio blob.
 *
 * Usage:
 * ```tsx
 * const { isRecording, startRecording, stopRecording, audioBlob } =
 *   useAudioRecorder();
 * ```
 */

"use client";

import { useState, useRef, useCallback } from "react";

/** Supported MIME types in order of preference. */
const MIME_CANDIDATES = [
  "audio/webm;codecs=opus",
  "audio/webm",
  "audio/ogg;codecs=opus",
  "audio/mp4",
];

/**
 * Pick the first supported MIME type for audio recording.
 */
function getSupportedMimeType(): string {
  for (const mime of MIME_CANDIDATES) {
    if (MediaRecorder.isTypeSupported(mime)) return mime;
  }
  return ""; // let the browser decide
}

export interface AudioRecorderState {
  /** Whether the microphone is currently recording. */
  isRecording: boolean;
  /** The recorded audio blob (null until recording completes). */
  audioBlob: Blob | null;
  /** Any error that occurred during recording. */
  error: string | null;
  /** Start capturing audio from the user's microphone. */
  startRecording: () => Promise<void>;
  /** Stop the current recording and produce the audioBlob. */
  stopRecording: () => void;
  /** Clear the current audio blob and error state. */
  reset: () => void;
}

export function useAudioRecorder(): AudioRecorderState {
  const [isRecording, setIsRecording] = useState(false);
  const [audioBlob, setAudioBlob] = useState<Blob | null>(null);
  const [error, setError] = useState<string | null>(null);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const streamRef = useRef<MediaStream | null>(null);

  // ---------------------------------------------------------------
  // Start Recording
  // ---------------------------------------------------------------
  const startRecording = useCallback(async () => {
    try {
      setError(null);
      setAudioBlob(null);
      chunksRef.current = [];

      // Request microphone access.
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          sampleRate: 16000,
        },
      });
      streamRef.current = stream;

      const mimeType = getSupportedMimeType();
      const recorder = new MediaRecorder(stream, {
        ...(mimeType ? { mimeType } : {}),
      });

      recorder.ondataavailable = (event: BlobEvent) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      recorder.onstop = () => {
        const blob = new Blob(chunksRef.current, {
          type: mimeType || "audio/webm",
        });
        setAudioBlob(blob);
        setIsRecording(false);

        // Release the microphone.
        streamRef.current?.getTracks().forEach((t) => t.stop());
        streamRef.current = null;
      };

      mediaRecorderRef.current = recorder;
      recorder.start(250); // collect data every 250ms
      setIsRecording(true);
    } catch (err: any) {
      const message =
        err?.name === "NotAllowedError"
          ? "Microphone permission denied."
          : `Recording error: ${err?.message || err}`;
      setError(message);
      setIsRecording(false);
    }
  }, []);

  // ---------------------------------------------------------------
  // Stop Recording
  // ---------------------------------------------------------------
  const stopRecording = useCallback(() => {
    if (
      mediaRecorderRef.current &&
      mediaRecorderRef.current.state !== "inactive"
    ) {
      mediaRecorderRef.current.stop();
    }
  }, []);

  // ---------------------------------------------------------------
  // Reset
  // ---------------------------------------------------------------
  const reset = useCallback(() => {
    setAudioBlob(null);
    setError(null);
    chunksRef.current = [];
  }, []);

  return {
    isRecording,
    audioBlob,
    error,
    startRecording,
    stopRecording,
    reset,
  };
}
