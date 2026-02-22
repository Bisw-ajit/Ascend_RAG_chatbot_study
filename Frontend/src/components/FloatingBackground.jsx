import React from 'react';
import { motion } from 'framer-motion';
export default function FloatingBackground() {
    return (
        <div className="absolute inset-0 z-0 overflow-hidden pointer-events-none bg-transparent">
            {/* Shape 1 - Top Left Blue */}
            <motion.div
                className="absolute top-[-10%] left-[-10%] w-[50vw] h-[50vw] rounded-full bg-[var(--color-accent)] opacity-[0.15] blur-[120px]"
                animate={{
                    x: [0, 50, -20, 0],
                    y: [0, -30, 40, 0],
                    scale: [1, 1.1, 0.9, 1],
                }}
                transition={{
                    duration: 15,
                    repeat: Infinity,
                    ease: "linear"
                }}
            />

            {/* Shape 2 - Bottom Right Accent */}
            <motion.div
                className="absolute bottom-[-20%] right-[-10%] w-[60vw] h-[60vw] rounded-full bg-[#1e2532] opacity-30 blur-[150px]"
                animate={{
                    x: [0, -60, 30, 0],
                    y: [0, 40, -50, 0],
                    scale: [1, 1.2, 0.8, 1],
                }}
                transition={{
                    duration: 18,
                    repeat: Infinity,
                    ease: "linear",
                    delay: 1
                }}
            />

            {/* Shape 3 - Center subtle glow */}
            <motion.div
                className="absolute top-[30%] left-[25%] w-[40vw] h-[40vw] rounded-full bg-[var(--color-accent)] opacity-[0.08] blur-[100px]"
                animate={{
                    opacity: [0.08, 0.12, 0.08],
                    scale: [1, 1.05, 1],
                }}
                transition={{
                    duration: 8,
                    repeat: Infinity,
                    ease: "easeInOut"
                }}
            />
        </div>
    );
}
