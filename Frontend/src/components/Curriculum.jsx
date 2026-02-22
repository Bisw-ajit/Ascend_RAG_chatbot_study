import React, { useEffect, useRef } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { FiSearch, FiCpu, FiShield } from 'react-icons/fi';

gsap.registerPlugin(ScrollTrigger);

const capabilities = [
    { id: 1, title: 'Semantic Search', tag: 'RETRIEVAL', description: 'Find answers instantly from your private knowledge base.', icon: FiSearch },
    { id: 2, title: 'Contextual Memory', tag: 'INTELLIGENCE', description: 'Maintains conversation history for nuanced responses.', icon: FiCpu },
    { id: 3, title: 'Automated Citations', tag: 'TRUST', description: 'Every fact generated links back to your source material.', icon: FiShield },
];

export default function Curriculum() {
    const containerRef = useRef(null);

    useEffect(() => {
        // Stagger fade-in for cards
        const cards = containerRef.current.querySelectorAll('.course-card');

        gsap.fromTo(cards,
            { opacity: 0, y: 30 },
            {
                opacity: 1,
                y: 0,
                duration: 0.8,
                stagger: 0.15,
                ease: 'power3.out',
                scrollTrigger: {
                    trigger: containerRef.current,
                    start: 'top 70%',
                }
            }
        );
    }, []);

    return (
        <section
            ref={containerRef}
            id="section-curriculum"
            data-section="curriculum"
            className="relative z-20 py-24 px-6 md:px-12 bg-[#0a0e17] text-white overflow-hidden"
        >
            {/* Dark Graphic Accents */}
            <div className="absolute top-0 right-0 w-[500px] h-[500px] bg-blue-900/10 rounded-full blur-[120px] pointer-events-none"></div>

            <div className="container mx-auto relative z-10">
                <div className="flex flex-col md:flex-row justify-between items-end mb-16 border-b border-white/10 pb-6">
                    <h2 className="text-3xl md:text-5xl font-serif font-bold tracking-tight">CORE CAPABILITIES</h2>
                    <a href="#" className="hidden md:flex items-center text-[12px] font-sans font-bold tracking-[0.15em] uppercase hover:text-[var(--color-accent)] transition-colors mt-6 md:mt-0 group">
                        See all features <span className="ml-2 transform group-hover:translate-x-1 transition-transform">→</span>
                    </a>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
                    {capabilities.map((cap, i) => (
                        <div key={i} className="course-card flex flex-col group cursor-pointer border border-white/5 p-8 md:p-10 rounded-2xl bg-[#111622] hover:shadow-[0_20px_40px_rgba(0,102,255,0.1)] hover:border-[var(--color-accent)]/50 transition-all duration-500 transform hover:-translate-y-2 relative overflow-hidden backdrop-blur-xl">
                            {/* Subtle background glow effect on hover */}
                            <div className="absolute top-0 right-0 w-48 h-48 bg-[var(--color-accent)] opacity-0 group-hover:opacity-[0.1] rounded-full blur-3xl transition-opacity duration-500 -mr-20 -mt-20 pointer-events-none"></div>

                            <div className="w-14 h-14 bg-white/5 text-white group-hover:bg-[var(--color-accent)]/20 group-hover:text-[var(--color-accent)] rounded-xl flex items-center justify-center mb-8 transition-colors duration-500 border border-white/5">
                                <cap.icon size={26} strokeWidth={1.5} />
                            </div>
                            <div className="text-[11px] font-sans font-bold tracking-[0.2em] uppercase text-[var(--color-accent)] mb-3">
                                {cap.tag}
                            </div>
                            <h3 className="text-2xl font-serif font-bold text-white leading-tight mb-4 group-hover:text-blue-200 transition-colors duration-300">
                                {cap.title}
                            </h3>
                            <div className="text-[#a0a0a0] text-[15px] font-sans leading-relaxed mb-6">
                                {cap.description}
                            </div>

                            {/* Card inner link arrow */}
                            <div className="mt-auto flex items-center text-[12px] font-bold tracking-widest text-[#a0a0a0] group-hover:text-[var(--color-accent)] transition-colors opacity-0 group-hover:opacity-100 transform translate-y-2 group-hover:translate-y-0 duration-300">
                                EXPLORE <span className="ml-2 drop-shadow-[0_0_8px_rgba(0,102,255,0.8)]">→</span>
                            </div>
                        </div>
                    ))}
                </div>

                <div className="md:hidden mt-12 text-center">
                    <a href="#" className="inline-flex items-center text-[12px] font-sans font-bold tracking-[0.15em] uppercase hover:text-[var(--color-accent)] transition-colors group">
                        See all features <span className="ml-2 transform group-hover:translate-x-1 transition-transform">→</span>
                    </a>
                </div>
            </div>
        </section>
    );
}
