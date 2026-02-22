import React, { useEffect, useRef } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

export default function Innovation() {
    const containerRef = useRef(null);

    useEffect(() => {
        // Reveal text from right and image from left
        const tl = gsap.timeline({
            scrollTrigger: {
                trigger: containerRef.current,
                start: 'top 60%',
                end: 'center center',
            }
        });

        tl.fromTo('.inno-img', { opacity: 0, x: -50 }, { opacity: 1, x: 0, duration: 1, ease: 'power3.out' })
            .fromTo('.inno-text', { opacity: 0, x: 50 }, { opacity: 1, x: 0, duration: 1, ease: 'power3.out' }, "-=0.8");
    }, []);

    return (
        <section
            ref={containerRef}
            id="section-impact"
            data-section="impact"
            className="relative z-20 py-32 px-6 md:px-12 bg-[#050510] text-white"
        >
            <div className="container mx-auto grid md:grid-cols-2 gap-16 lg:gap-24 items-center">
                {/* Left: SaaS UI Mockup Panel - Dark Mode */}
                {/* Added .hover-lift class and glow classes here */}
                <div className="inno-img aspect-[3/4] md:aspect-[4/5] relative bg-[#0C1017] overflow-hidden group ml-12 lg:ml-24 rounded-2xl border border-white/5 shadow-[0_30px_60px_rgba(0,0,0,0.5)] flex flex-col hover-lift glow-effect cursor-none">
                    {/* Browser/App Header */}
                    <div className="flex items-center space-x-2 p-5 border-b border-white/5 bg-white/5">
                        <div className="w-3 h-3 rounded-full bg-red-500/80"></div>
                        <div className="w-3 h-3 rounded-full bg-amber-500/80"></div>
                        <div className="w-3 h-3 rounded-full bg-green-500/80"></div>
                    </div>

                    <div className="flex-1 p-6 flex flex-col justify-end space-y-5 relative bg-[#0a0e17]">
                        {/* Background subtle elements */}
                        <div className="absolute top-10 right-10 w-32 h-32 bg-[var(--color-accent)]/10 rounded-full blur-[40px] pointer-events-none group-hover:bg-[var(--color-accent)]/20 transition-colors duration-500"></div>

                        {/* Context Retrieval Box */}
                        <div className="bg-[#111933]/50 border border-white/10 p-4 rounded-xl self-end w-5/6 shadow-sm transform group-hover:-translate-y-2 transition-transform duration-500 hover:border-[var(--color-accent)]/30">
                            <div className="flex justify-between items-center mb-3">
                                <div className="flex items-center space-x-2">
                                    <svg className="w-4 h-4 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                                    <span className="text-[10px] text-gray-400 font-bold uppercase tracking-widest">Knowledge Base</span>
                                </div>
                                <span className="text-[10px] text-[var(--color-accent)] bg-[var(--color-accent)]/20 px-2 py-1 rounded font-semibold border border-[var(--color-accent)]/30">Vector Match</span>
                            </div>
                            <div className="space-y-2 mt-2">
                                <div className="h-1.5 bg-white/10 rounded w-full"></div>
                                <div className="h-1.5 bg-white/10 rounded w-5/6"></div>
                                <div className="h-1.5 bg-white/10 rounded w-4/6"></div>
                            </div>
                        </div>

                        {/* Processing Connection */}
                        <div className="w-full flex justify-center py-1 opacity-40">
                            <svg className="w-5 h-5 text-[var(--color-accent)] animate-bounce" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M19 14l-7 7m0 0l-7-7m7 7V3" />
                            </svg>
                        </div>

                        {/* AI Response Box */}
                        <div className="bg-[#111622]/80 border border-[var(--color-accent)]/30 p-5 rounded-xl self-start w-[90%] shadow-[0_10px_30px_rgba(0,102,255,0.15)] transform group-hover:-translate-y-3 transition-transform duration-700 delay-100 relative">
                            {/* Accent line */}
                            <div className="absolute left-0 top-0 bottom-0 w-1 bg-[var(--color-accent)] rounded-l-xl"></div>

                            <div className="flex items-center space-x-2 mb-3">
                                <div className="w-6 h-6 rounded-full bg-[var(--color-accent)]/20 flex items-center justify-center">
                                    <svg className="w-3 h-3 text-[var(--color-accent)] animate-pulse" fill="currentColor" viewBox="0 0 24 24"><path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5" /></svg>
                                </div>
                                <span className="text-[11px] text-white font-bold uppercase tracking-wide">Synthesized Response</span>
                            </div>
                            <div className="space-y-2.5 mt-2">
                                <div className="h-2 bg-white/20 rounded w-full"></div>
                                <div className="h-2 bg-white/20 rounded w-11/12"></div>
                                <div className="h-2 bg-white/20 rounded w-3/4"></div>
                            </div>
                        </div>

                        {/* Chat Input */}
                        <div className="mt-4 bg-[#0a0e17] border border-white/10 rounded-full px-5 py-3.5 flex items-center shadow-sm group-hover:border-[var(--color-accent)]/50 transition-colors duration-500 z-10">
                            <span className="w-2 h-2 rounded-full bg-[var(--color-accent)] mr-3 animate-pulse"></span>
                            <div className="h-2 bg-white/10 rounded w-1/2 group-hover:w-3/4 transition-all duration-1000"></div>
                        </div>
                    </div>
                </div>

                {/* Right: Text Panel (60%) */}
                <div className="inno-text flex flex-col justify-center max-w-xl mx-auto md:mx-0">
                    <div className="text-[12px] uppercase tracking-[0.2em] mb-6 text-[var(--color-accent)] font-semibold">
                        03 \ INNOVATION
                    </div>

                    <h2 className="text-4xl md:text-[56px] font-serif font-bold text-white leading-[1.05] tracking-tight mb-8">
                        ASCENDING BEYOND <br />
                        <span className="text-[#888888]">HALLUCINATION</span>
                    </h2>

                    <p className="text-[#a0a0a0] font-sans text-[17px] leading-[1.8] mb-12">
                        The best AI doesn't feel generic. It feels like an extension of your own knowledge base. Our RAG architecture rises to meet your data — precisely calibrated to your context, your sources, your enterprise.
                    </p>

                    <div>
                        <button className="bg-[var(--color-accent)] text-white px-8 py-4 text-[13px] font-bold tracking-[0.1em] uppercase hover:bg-[var(--color-accent-hover)] transition-all duration-300 shadow-[0_0_20px_rgba(0,102,255,0.4)] rounded-full glow-effect">
                            START INTEGRATING
                        </button>
                    </div>
                </div>
            </div>
        </section>
    );
}

