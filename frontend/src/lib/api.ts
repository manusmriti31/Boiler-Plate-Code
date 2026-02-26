/**
 * API Client
 * ==========
 * Communication layer between the Next.js frontend and the Flask
 * backend.  All HTTP calls to the backend are centralised here.
 */

/** Base URL of the Flask backend (local development). */
const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:5000";

// ------------------------------------------------------------------
// Types
// ------------------------------------------------------------------

/** Shape of the response returned by `POST /api/chat`. */
export interface ChatResponse {
    transcript: string;
    response_text: string;
    audio_url: string | null;
}

// ------------------------------------------------------------------
// API Functions
// ------------------------------------------------------------------

/**
 * Send recorded audio to the backend agent and receive a response.
 *
 * @param audioBlob  - The recorded audio blob from MediaRecorder.
 * @returns          - The transcript, agent response text, and optional
 *                     audio URL for TTS playback.
 */
export async function sendAudioToAgent(audioBlob: Blob): Promise<ChatResponse> {
    const formData = new FormData();
    formData.append("audio", audioBlob, "recording.webm");

    const response = await fetch(`${API_BASE}/api/chat`, {
        method: "POST",
        body: formData,
    });

    if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(
            errorData.error || `API error: ${response.status} ${response.statusText}`
        );
    }

    return response.json();
}

/**
 * Reset the conversation history on the backend.
 */
export async function resetConversation(): Promise<void> {
    await fetch(`${API_BASE}/api/reset`, { method: "POST" });
}

/**
 * Build a full URL to stream a TTS audio file from the backend.
 *
 * @param audioPath - The relative path returned in `ChatResponse.audio_url`.
 * @returns         - Full URL to the audio file.
 */
export function getAudioUrl(audioPath: string): string {
    return `${API_BASE}${audioPath}`;
}
