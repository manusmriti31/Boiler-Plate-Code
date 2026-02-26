/**
 * TranscriptOverlay Component
 * ===========================
 * Displays the user's transcribed speech and the AI's text response
 * in a subtle, non-intrusive overlay below the VoiceOrb.
 *
 * - Fades in when new text is available.
 * - Separates user transcript from assistant response.
 * - Auto-scrolls for long conversations.
 */

"use client";

import { motion, AnimatePresence } from "framer-motion";

// ------------------------------------------------------------------
// Types
// ------------------------------------------------------------------

interface TranscriptOverlayProps {
    /** The user's transcribed speech (latest turn). */
    userText: string;
    /** The AI assistant's text response (latest turn). */
    assistantText: string;
    /** Whether content is currently loading. */
    isLoading?: boolean;
}

// ------------------------------------------------------------------
// Component
// ------------------------------------------------------------------

export default function TranscriptOverlay({
    userText,
    assistantText,
    isLoading = false,
}: TranscriptOverlayProps) {
    const hasContent = userText || assistantText || isLoading;

    return (
        <AnimatePresence mode="wait">
            {hasContent && (
                <motion.div
                    className="w-full max-w-md mx-auto px-6"
                    initial={{ opacity: 0, y: 15 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: 10 }}
                    transition={{ duration: 0.4, ease: "easeOut" }}
                >
                    <div
                        className="glass rounded-2xl px-5 py-4 space-y-3"
                        style={{ maxHeight: "180px", overflowY: "auto" }}
                    >
                        {/* User transcript */}
                        {userText && (
                            <motion.div
                                initial={{ opacity: 0, x: -8 }}
                                animate={{ opacity: 1, x: 0 }}
                                transition={{ duration: 0.3 }}
                            >
                                <p
                                    className="text-xs font-medium uppercase tracking-wider mb-1"
                                    style={{ color: "var(--text-muted)" }}
                                >
                                    You
                                </p>
                                <p
                                    className="text-sm leading-relaxed"
                                    style={{ color: "var(--text-secondary)" }}
                                >
                                    {userText}
                                </p>
                            </motion.div>
                        )}

                        {/* Loading indicator */}
                        {isLoading && !assistantText && (
                            <motion.div
                                className="flex items-center gap-2 pt-1"
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                            >
                                <div className="flex gap-1">
                                    {[0, 1, 2].map((i) => (
                                        <motion.span
                                            key={i}
                                            className="inline-block w-1.5 h-1.5 rounded-full"
                                            style={{ background: "var(--accent-bright)" }}
                                            animate={{ opacity: [0.3, 1, 0.3] }}
                                            transition={{
                                                duration: 1,
                                                repeat: Infinity,
                                                delay: i * 0.2,
                                            }}
                                        />
                                    ))}
                                </div>
                                <span
                                    className="text-xs"
                                    style={{ color: "var(--text-muted)" }}
                                >
                                    Thinking…
                                </span>
                            </motion.div>
                        )}

                        {/* Assistant response */}
                        {assistantText && (
                            <motion.div
                                initial={{ opacity: 0, x: -8 }}
                                animate={{ opacity: 1, x: 0 }}
                                transition={{ duration: 0.3, delay: 0.1 }}
                            >
                                <p
                                    className="text-xs font-medium uppercase tracking-wider mb-1"
                                    style={{ color: "var(--accent-bright)" }}
                                >
                                    Assistant
                                </p>
                                <p
                                    className="text-sm leading-relaxed"
                                    style={{ color: "var(--text-primary)" }}
                                >
                                    {assistantText}
                                </p>
                            </motion.div>
                        )}
                    </div>
                </motion.div>
            )}
        </AnimatePresence>
    );
}
