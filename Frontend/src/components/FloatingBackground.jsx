import React from 'react';

/*
 * FloatingBackground uses pure CSS keyframe animations instead of framer-motion.
 * This keeps blob animation on the GPU compositor thread only — no JS per-frame
 * overhead, no layout/paint triggers — drastically improving scroll smoothness.
 */
const styles = `
  @keyframes blob-drift-a {
    0%   { transform: translate(0px,   0px)   scale(1);   }
    33%  { transform: translate(50px,  -30px) scale(1.1); }
    66%  { transform: translate(-20px, 40px)  scale(0.9); }
    100% { transform: translate(0px,   0px)   scale(1);   }
  }
  @keyframes blob-drift-b {
    0%   { transform: translate(0px,   0px)   scale(1);   }
    33%  { transform: translate(-60px, 40px)  scale(1.2); }
    66%  { transform: translate(30px,  -50px) scale(0.8); }
    100% { transform: translate(0px,   0px)   scale(1);   }
  }
  @keyframes blob-pulse {
    0%, 100% { opacity: 0.08; transform: scale(1);    }
    50%       { opacity: 0.12; transform: scale(1.05); }
  }
  .blob-a {
    animation: blob-drift-a 15s linear infinite;
    will-change: transform;
  }
  .blob-b {
    animation: blob-drift-b 18s linear infinite 1s;
    will-change: transform;
  }
  .blob-c {
    animation: blob-pulse 8s ease-in-out infinite;
    will-change: transform, opacity;
  }
`;

export default function FloatingBackground() {
    return (
        <>
            <style>{styles}</style>
            <div className="absolute inset-0 z-0 overflow-hidden pointer-events-none bg-transparent">
                {/* Shape 1 - Top Left Blue */}
                <div
                    className="blob-a absolute top-[-10%] left-[-10%] w-[50vw] h-[50vw] rounded-full bg-[var(--color-accent)] opacity-[0.15]"
                    style={{ filter: 'blur(120px)' }}
                />

                {/* Shape 2 - Bottom Right Accent */}
                <div
                    className="blob-b absolute bottom-[-20%] right-[-10%] w-[60vw] h-[60vw] rounded-full bg-[#1e2532] opacity-30"
                    style={{ filter: 'blur(150px)' }}
                />

                {/* Shape 3 - Centre subtle glow */}
                <div
                    className="blob-c absolute top-[30%] left-[25%] w-[40vw] h-[40vw] rounded-full bg-[var(--color-accent)]"
                    style={{ filter: 'blur(100px)' }}
                />
            </div>
        </>
    );
}
