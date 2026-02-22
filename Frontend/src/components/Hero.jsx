import React, { useEffect, useRef, useState } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import FloatingBackground from './FloatingBackground';

gsap.registerPlugin(ScrollTrigger);

export default function Hero() {
    const triggerRef = useRef(null);
    const canvasRef = useRef(null);
    const imagesRef = useRef([]);
    const [imagesLoaded, setImagesLoaded] = useState(false);

    // Preload Animation Sequence using High-Performance ImageBitmaps
    useEffect(() => {
        let loadedCount = 0;
        const totalFrames = 240;
        const images = new Array(totalFrames);

        const loadSequence = async () => {
            const loadPromises = Array.from({ length: totalFrames }, (_, i) => {
                const num = String(i + 1).padStart(3, '0');
                const url = `/landing_image/ezgif-frame-${num}.jpg`;

                return new Promise((resolve) => {
                    const img = new Image();
                    img.src = url;
                    img.onload = async () => {
                        try {
                            // createImageBitmap is much faster for decoding on M2/Metal
                            const bitmap = await createImageBitmap(img);
                            images[i] = bitmap;
                            loadedCount++;
                            if (loadedCount === totalFrames) {
                                imagesRef.current = images;
                                setImagesLoaded(true);
                            }
                            resolve();
                        } catch (e) {
                            console.error("Failed to create bitmap", e);
                            resolve();
                        }
                    };
                    img.onerror = resolve;
                });
            });

            await Promise.all(loadPromises);
        };

        loadSequence();

        return () => {
            // Cleanup bitmaps to free GPU memory
            imagesRef.current.forEach(bmp => bmp?.close?.());
        };
    }, []);

    useEffect(() => {
        // Initial Cinematic text reveal
        const tlLoad = gsap.timeline({ defaults: { ease: 'power3.out' } });

        tlLoad.fromTo(".hero-label", { opacity: 0, y: 15, filter: 'blur(10px)' }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: 1.2, delay: 0.2 })
            .fromTo(".hero-heading .word", { opacity: 0, y: 20, filter: 'blur(15px)' }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: 1, stagger: 0.15 }, "-=0.8")
            .fromTo(".hero-word-learning", { opacity: 0, scale: 0.9, filter: 'blur(20px)' }, { opacity: 1, scale: 1, filter: 'blur(0px)', duration: 1.5, ease: 'expo.out' }, "-=0.7")
            .fromTo(".hero-cta", { opacity: 0, y: 15, filter: 'blur(10px)' }, { opacity: 1, y: 0, filter: 'blur(0px)', duration: 1.2 }, "-=1.0");

        // Wait for frames to load before setting up pinned scroll logic
        if (!imagesLoaded) return;

        const canvas = canvasRef.current;
        if (!canvas) return;
        const ctx = canvas.getContext('2d', { alpha: false, desynchronized: true });
        canvas.width = 1000;
        canvas.height = 1000;

        let lastRenderedFrame = -1;
        const render = (frame) => {
            const currentFrame = Math.round(frame);
            if (currentFrame === lastRenderedFrame) return;

            const bitmap = imagesRef.current[currentFrame];
            if (bitmap) {
                // drawing Bitmaps is ultra-fast on Apple Silicon
                ctx.drawImage(bitmap, 0, 0, canvas.width, canvas.height);
                lastRenderedFrame = currentFrame;
            }
        };
        // Render 1st frame immediately
        render(0);

        // Core Interaction: Pin the Hero section to act as a fullscreen canvas player
        const tl = gsap.timeline({
            scrollTrigger: {
                trigger: triggerRef.current,
                start: "top top",
                end: "+=6000",
                scrub: 1, // Reduced for snappier, more direct feel while still being smooth
                pin: true,
                anticipatePin: 1
            }
        });

        // 1. Fade the hero text out extremely quickly as soon as you scroll
        tl.to(".hero-fade-out", { opacity: 0, y: -80, duration: 0.05 }, 0)
            .to(".hero-word-learning", { opacity: 0, scale: 1.4, duration: 0.1 }, 0);

        // 2. Play the actual 240-frame sequence (The "Page Flip Transition")
        const obj = { frame: 0 };
        tl.to(obj, {
            frame: 239,
            snap: "frame",
            duration: 0.75,
            ease: "none",
            onUpdate: () => render(obj.frame)
        }, 0);

        // 3. Simultaneously scale the canvas gracefully for the cinematic effect
        tl.to(canvasRef.current, {
            scale: 2.5,
            y: "20%", // Keep it visually centered as it scales
            duration: 0.75,
            ease: "power1.inOut"
        }, 0);

        // 4. White Curtain effect: Fade the background to white before unpinning
        tl.to(".hero-bg-overlay", {
            opacity: 1,
            duration: 0.2
        }, 0.8);

        // 5. Fade out and slide the canvas up gracefully into the Philosophy section
        tl.to(canvasRef.current, {
            opacity: 0,
            y: "-30%",
            duration: 0.2,
            ease: "power2.inOut"
        }, 0.8);

    }, [imagesLoaded]);

    // Optimized Mouse Parallax Interaction using quickTo
    useEffect(() => {
        // Create quickSetter/quickTo functions for ultra-smooth performance
        const xTo = gsap.quickTo(".hero-fade-out", "x", { duration: 1, ease: "power2.out" });
        const yTo = gsap.quickTo(".hero-fade-out", "y", { duration: 1, ease: "power2.out" });
        const rXTo = gsap.quickTo(".hero-fade-out", "rotationX", { duration: 1, ease: "power2.out" });
        const rYTo = gsap.quickTo(".hero-fade-out", "rotationY", { duration: 1, ease: "power2.out" });

        const lxTo = gsap.quickTo(".hero-word-learning", "x", { duration: 1.2, ease: "power2.out" });
        const lyTo = gsap.quickTo(".hero-word-learning", "y", { duration: 1.2, ease: "power2.out" });
        const lrXTo = gsap.quickTo(".hero-word-learning", "rotationX", { duration: 1.2, ease: "power2.out" });
        const lrYTo = gsap.quickTo(".hero-word-learning", "rotationY", { duration: 1.2, ease: "power2.out" });

        const cxTo = gsap.quickTo(canvasRef.current, "x", { duration: 1.5, ease: "power2.out" });
        const cyTo = gsap.quickTo(canvasRef.current, "y", { duration: 1.5, ease: "power2.out" });
        const crXTo = gsap.quickTo(canvasRef.current, "rotationX", { duration: 1.5, ease: "power2.out" });
        const crYTo = gsap.quickTo(canvasRef.current, "rotationY", { duration: 1.5, ease: "power2.out" });

        const handleMouseMove = (e) => {
            const { clientX, clientY } = e;
            const { innerWidth, innerHeight } = window;

            const xPos = (clientX / innerWidth - 0.5) * 2;
            const yPos = (clientY / innerHeight - 0.5) * 2;

            xTo(xPos * -20);
            yTo(yPos * -20);
            rXTo(yPos * -2);
            rYTo(xPos * 2);

            lxTo(xPos * -35);
            lyTo(yPos * -35);
            lrXTo(yPos * -4);
            lrYTo(xPos * 4);

            if (canvasRef.current) {
                cxTo(xPos * 15);
                cyTo(yPos * 15);
                crXTo(yPos * -2);
                crYTo(xPos * 2);
            }
        };

        window.addEventListener('mousemove', handleMouseMove);
        return () => window.removeEventListener('mousemove', handleMouseMove);
    }, []);

    const titleWords1 = "THE EVOLUTION OF".split(" ");

    return (
        <section
            ref={triggerRef}
            data-section="hero"
            id="section-hero"
            className="relative h-screen w-full bg-[#050510] overflow-hidden z-10"
        >
            <FloatingBackground />

            {/* Subtle Gradient Atmosphere instead of White Overlay */}
            <div className="hero-bg-overlay absolute inset-0 bg-gradient-to-b from-transparent to-[#050510] opacity-0 z-0 pointer-events-none"></div>

            {/* The Sequence Canvas. Protected inside the pinned Hero! */}
            <div className="absolute inset-0 flex items-center justify-center z-10 pointer-events-none mt-[10vh]">
                <canvas
                    ref={canvasRef}
                    className="w-[80vw] h-[80vw] max-w-[800px] max-h-[800px] object-contain mix-blend-difference opacity-90 transition-opacity will-change-transform"
                    style={{ transform: 'translateZ(0)' }} // Force hardware acceleration
                />
            </div>

            {/* Initial Hero Content Grid */}
            <div className="absolute inset-0 w-full h-full flex flex-col items-center justify-center pointer-events-none z-20 mt-[-5%] lg:mt-[-10%]">
                <div className="text-center flex flex-col items-center justify-center w-full max-w-4xl mx-auto mix-blend-difference will-change-transform">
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

                    <h1 className="hero-word-learning text-5xl md:text-7xl lg:text-[80px] text-white font-serif font-bold tracking-tight glow-text opacity-0 transition-colors mix-blend-screen mix-blend-plus-lighter will-change-transform">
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

