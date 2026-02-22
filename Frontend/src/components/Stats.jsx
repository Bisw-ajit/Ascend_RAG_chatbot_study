import React, { useEffect, useRef } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { motion, useInView } from 'framer-motion';

gsap.registerPlugin(ScrollTrigger);

export default function Stats() {
    const containerRef = useRef(null);
    const isInView = useInView(containerRef, { once: true, amount: 0.2 });

    useEffect(() => {
        if (!isInView) return;

        const stats = containerRef.current.querySelectorAll('.stat-number');

        stats.forEach(stat => {
            const target = parseInt(stat.getAttribute('data-target'), 10);

            gsap.to(stat, {
                innerHTML: target,
                duration: 2.5,
                ease: 'power3.out',
                snap: { innerHTML: 1 },
                onUpdate: function () {
                    stat.innerHTML = Math.ceil(this.targets()[0].innerHTML).toLocaleString() + (stat.getAttribute('data-suffix') || '');
                }
            });
        });
    }, [isInView]);

    const containerVariants = {
        hidden: { opacity: 0 },
        visible: {
            opacity: 1,
            transition: {
                staggerChildren: 0.2
            }
        }
    };

    const itemVariants = {
        hidden: { opacity: 0, y: 30 },
        visible: { opacity: 1, y: 0, transition: { duration: 0.8, ease: "easeOut" } }
    };

    return (
        <section
            ref={containerRef}
            className="relative z-20 py-24 px-6 md:px-12 bg-[#050510] text-white border-y border-white/5 overflow-hidden"
        >
            <div className="container mx-auto">
                <motion.div
                    className="grid grid-cols-2 md:grid-cols-4 gap-12 text-center md:text-left divide-x divide-transparent md:divide-white/10 items-start justify-center"
                    variants={containerVariants}
                    initial="hidden"
                    animate={isInView ? "visible" : "hidden"}
                >
                    <motion.div variants={itemVariants} className="flex flex-col md:pl-0 sm:pl-8 hover-lift p-4 rounded-xl hover:bg-white/[0.02] cursor-none">
                        <span className="stat-number text-5xl md:text-6xl font-sans font-bold text-white mb-4" data-target="1000000" data-suffix="+">0</span>
                        <span className="text-[12px] font-sans font-bold text-[#888] tracking-[0.15em] uppercase">Queries</span>
                        <span className="text-[13px] font-sans text-[var(--color-accent)] font-semibold mt-1 glow-text">Answered</span>
                    </motion.div>

                    <motion.div variants={itemVariants} className="flex flex-col md:pl-16 hover-lift p-4 rounded-xl hover:bg-white/[0.02] cursor-none">
                        <span className="stat-number text-5xl md:text-6xl font-sans font-bold text-white mb-4" data-target="99" data-suffix="%">0</span>
                        <span className="text-[12px] font-sans font-bold text-[#888] tracking-[0.15em] uppercase">Accuracy</span>
                        <span className="text-[13px] font-sans text-[#a0a0a0] mt-1">Rate</span>
                    </motion.div>

                    <motion.div variants={itemVariants} className="flex flex-col md:pl-16 hover-lift p-4 rounded-xl hover:bg-white/[0.02] cursor-none">
                        <span className="stat-number text-5xl md:text-6xl font-sans font-bold text-white mb-4" data-target="50" data-suffix="ms">0</span>
                        <span className="text-[12px] font-sans font-bold text-[#888] tracking-[0.15em] uppercase">Response</span>
                        <span className="text-[13px] font-sans text-[#a0a0a0] mt-1">Time</span>
                    </motion.div>

                    <motion.div variants={itemVariants} className="flex flex-col md:pl-16 hover-lift p-4 rounded-xl hover:bg-white/[0.02] cursor-none">
                        <span className="text-5xl md:text-6xl font-sans font-bold text-[var(--color-accent)] mb-4 drop-shadow-[0_0_15px_rgba(0,102,255,0.4)]">#1</span>
                        <span className="text-[12px] font-sans font-bold text-[#888] tracking-[0.15em] uppercase">Rated Platform</span>
                        <span className="text-[13px] font-sans text-[#a0a0a0] mt-1">for AI Context 2025</span>
                    </motion.div>
                </motion.div>
            </div>
        </section>
    );
}

