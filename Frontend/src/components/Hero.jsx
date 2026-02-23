import React, { useEffect, useRef, useState } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import FloatingBackground from './FloatingBackground';

gsap.registerPlugin(ScrollTrigger);

export default function Hero() {
    const triggerRef = useRef(null);
    const canvasRef = useRef(null);
    const imagesRef = useRef([]);
    const ctxRef = useRef(null);
    const [firstFrameReady, setFirstFrameReady] = useState(false);
    const [imagesLoaded, setImagesLoaded] = useState(false);

    // ─── Phase 1 : load frame-0 first → show canvas immediately ────────────
    // ─── Phase 2 : load remaining frames in the background ──────────────────
    useEffect(() => {
        const TOTAL = 95;
        const images = new Array(TOTAL);

        const loadFrame = (i) =>
            new Promise((resolve) => {
                const num = String(i + 1).padStart(3, '0');
                const img = new Image();
                img.src = `/landing_image/ezgif-frame-${num}.png`;
                img.onload = async () => {
                    try { images[i] = await createImageBitmap(img); } catch (_) { }
                    resolve();
                };
                img.onerror = resolve;
            });

        const run = async () => {
            // — frame 0 first ————————————————————————————————
            await loadFrame(0);
            imagesRef.current = images;

            // Set canvas size & draw frame-0, store ctx for reuse
            const canvas = canvasRef.current;
            if (canvas) {
                canvas.width = 1000;
                canvas.height = 1000;
                const ctx = canvas.getContext('2d', { alpha: false, desynchronized: true });
                ctxRef.current = ctx;
                if (images[0]) ctx.drawImage(images[0], 0, 0, 1000, 1000);
            }
            setFirstFrameReady(true);   // ← canvas fades in NOW

            // — rest of frames (1-94) in background ————————————————————
            await Promise.all(
                Array.from({ length: TOTAL - 1 }, (_, i) => loadFrame(i + 1))
            );
            imagesRef.current = images;
            setImagesLoaded(true);      // ← scroll animation can now start
        };

        run();
        return () => { imagesRef.current.forEach(b => b?.close?.()); };
    }, []);

    // ─── Text entrance (runs once, immediately on mount) ────────────────────
    useEffect(() => {
        const tl = gsap.timeline({ defaults: { ease: 'power3.out' } });
        tl.fromTo('.hero-label',
            { opacity: 0, y: 15, filter: 'blur(10px)' },
            { opacity: 1, y: 0, filter: 'blur(0px)', duration: 1.2, delay: 0.2 })
            .fromTo('.hero-heading .word',
                { opacity: 0, y: 20, filter: 'blur(15px)' },
                { opacity: 1, y: 0, filter: 'blur(0px)', duration: 1, stagger: 0.15 }, '-=0.8')
            .fromTo('.hero-word-learning',
                { opacity: 0, scale: 0.9, filter: 'blur(20px)' },
                { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 1.5, ease: 'expo.out' }, '-=0.7')
            .fromTo('.hero-cta',
                { opacity: 0, y: 15, filter: 'blur(10px)' },
                { opacity: 1, y: 0, filter: 'blur(0px)', duration: 1.2 }, '-=1.0');
    }, []);

    // ─── Scroll animation — starts as soon as frame 0 is visible ────────────
    useEffect(() => {
        if (!firstFrameReady) return;

        const canvas = canvasRef.current;
        const ctx = ctxRef.current;
        if (!canvas || !ctx) return;

        let lastFrame = -1;
        const render = (frame) => {
            const f = Math.round(frame);
            if (f === lastFrame) return;
            const bmp = imagesRef.current[f];
            if (bmp) {
                ctx.drawImage(bmp, 0, 0, canvas.width, canvas.height);
                lastFrame = f;
            }
        };
        render(0); // ensure frame 0 is painted before scroll starts

        const obj = { frame: 0 };

        const tl = gsap.timeline({
            scrollTrigger: {
                trigger: triggerRef.current,
                start: 'top top',
                end: '+=3500',
                scrub: 0.5,
                pin: true,
                anticipatePin: 1,
            }
        });

        // 1. instantly clear hero text on first scroll pixel
        tl.to('.hero-fade-out', { opacity: 0, y: -80, duration: 0.05 }, 0)
            .to('.hero-word-learning', { opacity: 0, scale: 1.4, duration: 0.1 }, 0);

        // 2. drive the frame sequence (book opening)
        tl.to(obj, {
            frame: 94,
            snap: 'frame',
            duration: 0.75,
            ease: 'none',
            onUpdate: () => render(obj.frame),
        }, 0);

        // 3. scale canvas for cinematic zoom
        tl.to(canvas, {
            scale: 2.5,
            y: '20%',
            duration: 0.75,
            ease: 'power1.inOut',
        }, 0);

        // 4. bg overlay fade
        tl.to('.hero-bg-overlay', { opacity: 1, duration: 0.2 }, 0.8);

        // 5. fade canvas out as it exits
        tl.to(canvas, { opacity: 0, y: '-30%', duration: 0.2, ease: 'power2.inOut' }, 0.8);

        return () => { ScrollTrigger.getAll().forEach(st => st.kill()); };
    }, [firstFrameReady]);

    // ─── Mouse parallax ─────────────────────────────────────────────────────
    useEffect(() => {
        const xTo = gsap.quickTo('.hero-fade-out', 'x', { duration: 1, ease: 'power2.out' });
        const yTo = gsap.quickTo('.hero-fade-out', 'y', { duration: 1, ease: 'power2.out' });
        const rXTo = gsap.quickTo('.hero-fade-out', 'rotationX', { duration: 1, ease: 'power2.out' });
        const rYTo = gsap.quickTo('.hero-fade-out', 'rotationY', { duration: 1, ease: 'power2.out' });

        const lxTo = gsap.quickTo('.hero-word-learning', 'x', { duration: 1.2, ease: 'power2.out' });
        const lyTo = gsap.quickTo('.hero-word-learning', 'y', { duration: 1.2, ease: 'power2.out' });
        const lrXTo = gsap.quickTo('.hero-word-learning', 'rotationX', { duration: 1.2, ease: 'power2.out' });
        const lrYTo = gsap.quickTo('.hero-word-learning', 'rotationY', { duration: 1.2, ease: 'power2.out' });

        const cxTo = gsap.quickTo(canvasRef.current, 'x', { duration: 1.5, ease: 'power2.out' });
        const cyTo = gsap.quickTo(canvasRef.current, 'y', { duration: 1.5, ease: 'power2.out' });
        const crXTo = gsap.quickTo(canvasRef.current, 'rotationX', { duration: 1.5, ease: 'power2.out' });
        const crYTo = gsap.quickTo(canvasRef.current, 'rotationY', { duration: 1.5, ease: 'power2.out' });

        const onMove = (e) => {
            const xPos = (e.clientX / window.innerWidth - 0.5) * 2;
            const yPos = (e.clientY / window.innerHeight - 0.5) * 2;
            xTo(xPos * -20); yTo(yPos * -20); rXTo(yPos * -2); rYTo(xPos * 2);
            lxTo(xPos * -35); lyTo(yPos * -35); lrXTo(yPos * -4); lrYTo(xPos * 4);
            if (canvasRef.current) { cxTo(xPos * 15); cyTo(yPos * 15); crXTo(yPos * -2); crYTo(xPos * 2); }
        };

        window.addEventListener('mousemove', onMove);
        return () => window.removeEventListener('mousemove', onMove);
    }, []);

    const titleWords1 = 'THE EVOLUTION OF'.split(' ');

    return (
        <section
            ref={triggerRef}
            data-section="hero"
            id="section-hero"
            className="relative h-screen w-full bg-[#050510] overflow-hidden z-10"
        >
            <FloatingBackground />

            <div className="hero-bg-overlay absolute inset-0 bg-gradient-to-b from-transparent to-[#050510] opacity-0 z-0 pointer-events-none" />

            {/* Sequence Canvas */}
            <div className="absolute inset-0 flex items-center justify-center z-10 pointer-events-none mt-[10vh]">
                <canvas
                    ref={canvasRef}
                    className="w-[80vw] h-[80vw] max-w-[800px] max-h-[800px] object-contain will-change-transform"
                    style={{
                        transform: 'translateZ(0)',
                        opacity: firstFrameReady ? 0.9 : 0,
                        transition: 'opacity 0.3s ease',
                    }}
                />
            </div>

            {/* Hero Content */}
            <div className="absolute inset-0 w-full h-full flex flex-col items-center justify-center pointer-events-none z-20 mt-[-5%] lg:mt-[-10%]">
                <div className="text-center flex flex-col items-center justify-center w-full max-w-4xl mx-auto will-change-transform">
                    <div className="hero-fade-out flex flex-col items-center will-change-transform">
                        <div className="hero-label opacity-0 text-[#cccccc] text-[12px] uppercase tracking-[0.2em] mb-6 font-semibold">
                            WELCOME
                        </div>
                        <h1 className="hero-heading text-5xl md:text-7xl lg:text-[80px] font-serif font-bold leading-[1.1] mb-2 tracking-tight text-white">
                            <div className="flex flex-wrap justify-center overflow-hidden">
                                {titleWords1.map((word, i) => (
                                    <span key={i} className="word inline-block mr-3 md:mr-4 opacity-0">{word}</span>
                                ))}
                            </div>
                        </h1>
                    </div>

                    <h1 className="hero-word-learning text-5xl md:text-7xl lg:text-[80px] text-white font-serif font-bold tracking-tight glow-text opacity-0 will-change-transform">
                        INTELLIGENCE
                    </h1>

                    <div className="hero-fade-out hero-cta opacity-0 mt-12 mb-4 pointer-events-auto">
                        <button
                            onClick={() => window.location.href = 'http://localhost:3000'}
                            className="bg-[var(--color-accent)] text-white px-8 py-4 text-[13px] font-bold tracking-[0.1em] uppercase hover:bg-[var(--color-accent-hover)] transition-all duration-300 shadow-[0_0_30px_rgba(0,102,255,0.4)] relative z-50 cursor-pointer rounded-full glow-effect"
                        >
                            EXPLORE CAPABILITIES
                        </button>
                    </div>
                </div>
            </div>
        </section>
    );
}
