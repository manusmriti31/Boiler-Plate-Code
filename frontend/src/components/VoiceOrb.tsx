/**
 * VoiceOrb Component
 * ==================
 * The primary UI element — an animated circular orb that serves as
 * the voice interface.  Click to start/stop recording.
 *
 * States:
 *  - IDLE       → Gentle breathing pulse, soft glow.
 *  - LISTENING  → Active pulse + expanding ripple rings.
 *  - PROCESSING → Spinning gradient + pulsing glow.
 *  - SPEAKING   → Bright steady glow with subtle wave.
 */

"use client";

import { motion, AnimatePresence, type Variants } from "framer-motion";

// ------------------------------------------------------------------
// Types
// ------------------------------------------------------------------

export type OrbState = "idle" | "listening" | "processing" | "speaking";

interface VoiceOrbProps {
    /** Current state of the orb animation. */
    state: OrbState;
    /** Called when the user clicks the orb. */
    onClick: () => void;
    /** Whether the orb is disabled (e.g. during processing). */
    disabled?: boolean;
}

// ------------------------------------------------------------------
// Animation Variants
// ------------------------------------------------------------------

const orbVariants: Variants = {
    idle: {
        scale: [1, 1.04, 1],
        transition: {
            duration: 3,
            repeat: Infinity,
            ease: "easeInOut",
        },
    },
    listening: {
        scale: [1, 1.12, 1],
        transition: {
            duration: 1.2,
            repeat: Infinity,
            ease: "easeInOut",
        },
    },
    processing: {
        scale: [1, 1.06, 1],
        rotate: [0, 360],
        transition: {
            scale: { duration: 2, repeat: Infinity, ease: "easeInOut" },
            rotate: { duration: 4, repeat: Infinity, ease: "linear" },
        },
    },
    speaking: {
        scale: [1, 1.05, 1],
        transition: {
            duration: 1.8,
            repeat: Infinity,
            ease: "easeInOut",
        },
    },
};

const glowVariants: Variants = {
    idle: {
        opacity: [0.3, 0.5, 0.3],
        scale: [1, 1.1, 1],
        transition: { duration: 3, repeat: Infinity, ease: "easeInOut" },
    },
    listening: {
        opacity: [0.4, 0.8, 0.4],
        scale: [1, 1.3, 1],
        transition: { duration: 1.2, repeat: Infinity, ease: "easeInOut" },
    },
    processing: {
        opacity: [0.3, 0.6, 0.3],
        scale: [1, 1.2, 1],
        transition: { duration: 2, repeat: Infinity, ease: "easeInOut" },
    },
    speaking: {
        opacity: [0.5, 0.7, 0.5],
        scale: [1, 1.15, 1],
        transition: { duration: 1.8, repeat: Infinity, ease: "easeInOut" },
    },
};

// ------------------------------------------------------------------
// Labels for each state
// ------------------------------------------------------------------

const STATE_LABELS: Record<OrbState, string> = {
    idle: "Tap to speak",
    listening: "Listening…",
    processing: "Thinking…",
    speaking: "Speaking…",
};

// ------------------------------------------------------------------
// Component
// ------------------------------------------------------------------

export default function VoiceOrb({
    state,
    onClick,
    disabled = false,
}: VoiceOrbProps) {
    return (
        <div className="relative flex flex-col items-center gap-8">
            {/* ---------- Outer Glow Layer ---------- */}
            <motion.div
                className="absolute w-52 h-52 rounded-full"
                style={{
                    background:
                        "radial-gradient(circle, var(--accent-glow) 0%, transparent 70%)",
                    filter: "blur(30px)",
                }}
                variants={glowVariants}
                animate={state}
            />

            {/* ---------- Ripple Rings (visible during listening) ---------- */}
            <AnimatePresence>
                {state === "listening" && (
                    <>
                        {[0, 1, 2].map((i) => (
                            <motion.div
                                key={`ripple-${i}`}
                                className="absolute w-40 h-40 rounded-full border border-indigo-400/30"
                                initial={{ scale: 1, opacity: 0.4 }}
                                animate={{ scale: 2.5, opacity: 0 }}
                                exit={{ opacity: 0 }}
                                transition={{
                                    duration: 2,
                                    repeat: Infinity,
                                    delay: i * 0.6,
                                    ease: "easeOut",
                                }}
                            />
                        ))}
                    </>
                )}
            </AnimatePresence>

            {/* ---------- Main Orb ---------- */}
            <motion.button
                onClick={onClick}
                disabled={disabled}
                className="relative z-10 w-40 h-40 rounded-full cursor-pointer focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-400/50 disabled:cursor-not-allowed disabled:opacity-50"
                style={{
                    background:
                        state === "listening"
                            ? "linear-gradient(135deg, #ef4444 0%, #f97316 50%, #ef4444 100%)"
                            : "linear-gradient(135deg, var(--orb-gradient-start) 0%, var(--orb-gradient-mid) 50%, var(--orb-gradient-end) 100%)",
                    boxShadow:
                        state === "listening"
                            ? "0 0 40px rgba(239, 68, 68, 0.4), 0 0 80px rgba(239, 68, 68, 0.15)"
                            : "0 0 40px var(--accent-glow), 0 0 80px rgba(99, 102, 241, 0.15)",
                }}
                variants={orbVariants}
                animate={state}
                whileHover={{ scale: 1.08 }}
                whileTap={{ scale: 0.95 }}
            >
                {/* Inner highlight / glass effect */}
                <div
                    className="absolute inset-3 rounded-full"
                    style={{
                        background:
                            "radial-gradient(circle at 35% 35%, rgba(255,255,255,0.2) 0%, transparent 60%)",
                    }}
                />

                {/* Centre icon */}
                <div className="flex items-center justify-center h-full">
                    {state === "listening" ? (
                        /* Stop icon (square) */
                        <motion.div
                            className="w-8 h-8 rounded-sm bg-white/90"
                            initial={{ scale: 0 }}
                            animate={{ scale: 1 }}
                            transition={{ type: "spring", stiffness: 300 }}
                        />
                    ) : state === "processing" ? (
                        /* Loading dots */
                        <div className="flex gap-1.5">
                            {[0, 1, 2].map((i) => (
                                <motion.div
                                    key={i}
                                    className="w-2.5 h-2.5 rounded-full bg-white/80"
                                    animate={{ y: [0, -8, 0] }}
                                    transition={{
                                        duration: 0.6,
                                        repeat: Infinity,
                                        delay: i * 0.15,
                                    }}
                                />
                            ))}
                        </div>
                    ) : (
                        /* Microphone icon (SVG) */
                        <svg
                            xmlns="http://www.w3.org/2000/svg"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth={1.5}
                            className="w-10 h-10 text-white/90"
                        >
                            <path
                                strokeLinecap="round"
                                strokeLinejoin="round"
                                d="M12 18.75a6 6 0 006-6v-1.5m-6 7.5a6 6 0 01-6-6v-1.5m6 7.5v3.75m-3.75 0h7.5M12 15.75a3 3 0 01-3-3V4.5a3 3 0 116 0v8.25a3 3 0 01-3 3z"
                            />
                        </svg>
                    )}
                </div>
            </motion.button>

            {/* ---------- State Label ---------- */}
            <motion.p
                className="text-sm tracking-wide"
                style={{ color: "var(--text-secondary)" }}
                key={state}
                initial={{ opacity: 0, y: 5 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3 }}
            >
                {STATE_LABELS[state]}
            </motion.p>
        </div>
    );
}
