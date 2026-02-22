import React, { useEffect, useRef } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import BotModel from './BotModel';

gsap.registerPlugin(ScrollTrigger);

export default function Philosophy() {
    const containerRef = useRef(null);
    const headlineRef = useRef(null);

    useEffect(() => {
        const chars = headlineRef.current.querySelectorAll('.char');

        gsap.fromTo(chars,
            { opacity: 0.1, y: 10 },
            {
                opacity: 1,
                y: 0,
                stagger: 0.1,
                ease: 'power3.out',
                scrollTrigger: {
                    trigger: containerRef.current,
                    start: "top 75%",
                    end: "top 30%",
                    scrub: 1
                }
            }
        );
    }, []);

    const titleSplit = "CONTEXT DRIVEN INTELLIGENCE".split("");

    return (
        <section
            ref={containerRef}
            id="section-philosophy"
            data-section="philosophy"
            className="relative z-20 py-48 px-6 md:px-12 bg-[#050510] text-white min-h-screen flex items-center shadow-[0_-20px_50px_rgba(0,0,0,0.8)] overflow-hidden"
        >
            {/* Background Atmosphere */}
            <div className="absolute inset-0 pointer-events-none opacity-40">
                <div className="absolute -left-32 top-1/4 w-96 h-96 bg-[var(--color-accent)]/10 rounded-full blur-[100px] animate-pulse"></div>
                <div className="absolute right-0 bottom-0 w-[500px] h-[500px] bg-purple-500/10 rounded-full blur-[150px]"></div>
            </div>

            <div className="container mx-auto grid md:grid-cols-2 gap-16 lg:gap-24 items-center relative z-10">
                {/* 3rd Bot Graphic - React Three Fiber 3D Model */}
                <div className="aspect-[4/5] relative md:flex hidden items-center justify-center -ml-8">
                    {/* Decorative Corner Plus Signs */}
                    <div className="absolute top-8 left-8 text-[var(--color-midgray)] text-xl font-light leading-none pointer-events-none opacity-50">+</div>
                    <div className="absolute bottom-8 right-8 text-[var(--color-midgray)] text-xl font-light leading-none pointer-events-none opacity-50">+</div>
                    <div className="absolute top-8 right-8 text-[var(--color-midgray)] text-xl font-light leading-none pointer-events-none opacity-50">+</div>
                    <div className="absolute bottom-8 left-8 text-[var(--color-midgray)] text-xl font-light leading-none pointer-events-none opacity-50">+</div>

                    {/* R3F Canvas Model */}
                    <div className="absolute inset-4 z-20">
                        <BotModel />
                    </div>
                </div>

                {/* Right Text Panel */}
                <div className="bg-[#0a0e17]/80 backdrop-blur-md p-8 md:p-12 rounded-2xl border border-white/5 shadow-2xl z-30 transform hover:-translate-y-2 transition-transform duration-500">
                    <div className="text-[11px] font-bold tracking-widest uppercase text-[var(--color-accent)] mb-6 flex items-center">
                        <span className="w-8 h-[1px] bg-[var(--color-accent)] mr-4"></span>
                        Our Philosophy
                    </div>

                    <h2
                        ref={headlineRef}
                        className="text-4xl md:text-[52px] font-sans font-bold text-white leading-[1.1] mb-10 tracking-tight"
                    >
                        {titleSplit.map((char, i) => (
                            <span key={i} className="char inline-block">{char === " " ? "\u00A0" : char}</span>
                        ))}
                    </h2>

                    <div className="space-y-6 text-[#a0a0a0] font-sans text-[17px] leading-[1.7] max-w-xl">
                        <p>
                            Ordinary AI models guess the answers. We ground them. Every response generated is built on <span className="text-white font-medium">precision retrieval</span> — complex queries matched intelligently against your actual data, then delivered with the clarity and accuracy that creates genuine trust.
                        </p>
                        <p>
                            We believe the most transformative AI interactions happen when generative capabilities are anchored in reliable knowledge bases. No fabrications, no hallucinations.
                        </p>
                    </div>

                    <div className="mt-12">
                        <a href="#architecture" className="group inline-flex items-center justify-center bg-[var(--color-accent)]/10 border border-[var(--color-accent)]/30 px-6 py-3 rounded-full text-[12px] font-sans font-bold tracking-[0.15em] uppercase text-[var(--color-accent)] hover:bg-[var(--color-accent)] hover:text-white transition-all duration-300">
                            Our Architecture
                            <span className="ml-3 transform group-hover:translate-x-2 transition-transform duration-300">→</span>
                        </a>
                    </div>
                </div>
            </div>
        </section>
    );
}
