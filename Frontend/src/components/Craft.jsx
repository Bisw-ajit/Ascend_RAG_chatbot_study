import React, { useRef } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { motion, useInView } from 'framer-motion';

gsap.registerPlugin(ScrollTrigger);

export default function Craft() {
    const containerRef = useRef(null);
    const isInView = useInView(containerRef, { once: true, amount: 0.3 });

    const containerVariants = {
        hidden: { opacity: 0 },
        visible: {
            opacity: 1,
            transition: {
                staggerChildren: 0.2
            }
        }
    };

    const cardVariants = {
        hidden: { opacity: 0, x: 50 },
        visible: { opacity: 1, x: 0, transition: { duration: 0.8, ease: "easeOut" } }
    };

    return (
        <section
            ref={containerRef}
            id="section-craft"
            className="relative z-20 min-h-screen py-32 px-6 md:px-24 bg-[#050510] text-white flex items-center overflow-hidden"
        >
            {/* Left Scroll Indicator Side Line */}
            <div className="hidden lg:flex flex-col items-center absolute left-8 top-1/2 -translate-y-1/2 opacity-30">
                <div className="w-[1px] h-32 bg-white"></div>
                <div className="transform -rotate-90 my-16 text-[10px] font-sans font-bold tracking-[0.2em] whitespace-nowrap text-white">03 \ IMPACT</div>
                <div className="w-[1px] h-32 bg-white"></div>
            </div>

            {/* SaaS Style Background Tech Grid & Glow - Deep Blue Theme */}
            <div className="absolute inset-0 pointer-events-none overflow-hidden">
                <div className="absolute inset-0 bg-[linear-gradient(to_right,#111933_1px,transparent_1px),linear-gradient(to_bottom,#111933_1px,transparent_1px)] bg-[size:5rem_5rem] [mask-image:radial-gradient(ellipse_70%_60%_at_50%_50%,#000_60%,transparent_100%)] opacity-80"></div>
                <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] bg-[var(--color-accent)]/10 rounded-full blur-[120px]"></div>
            </div>

            <div className="container mx-auto relative z-10 grid lg:grid-cols-2 gap-16 lg:gap-24 items-center pl-0 lg:pl-16">
                {/* Left Side: Modern SaaS Text */}
                <div className="flex flex-col relative z-20">
                    <div className="inline-flex items-center space-x-2 text-[11px] font-bold tracking-widest uppercase text-[var(--color-accent)] mb-8 bg-[#0a1128] px-4 py-2 rounded-full w-fit border border-[var(--color-accent)]/20 shadow-[0_0_15px_rgba(0,102,255,0.15)] glow-effect">
                        <span className="w-2 h-2 rounded-full bg-[var(--color-accent)] animate-pulse"></span>
                        <span>02 \ PRECISION PIPELINE</span>
                    </div>

                    <h2 className="text-4xl md:text-5xl lg:text-[64px] font-serif font-bold leading-[1.1] tracking-tight mb-8 text-white">
                        Context-Aware <br />
                        <span className="text-[#888888]">Insight Generation</span>
                    </h2>

                    <p className="text-[16px] md:text-[17px] font-sans text-[#a0a0a0] leading-[1.8] max-w-xl mb-12">
                        Like precision manufacturing that removes noise without sacrificing critical information, our intelligent retrieval pipeline eliminates hallucinations entirely. We distill your enterprise data into instant, highly accurate AI responses.
                    </p>

                    <div className="flex items-center space-x-6">
                        <button className="bg-white text-black hover:bg-[#e0e0e0] px-8 py-4 rounded text-[12px] font-bold tracking-[0.1em] uppercase transition-all duration-300 shadow-[0_0_20px_rgba(255,255,255,0.1)] glow-effect cursor-none">
                            READ THE DOCS
                        </button>
                    </div>
                </div>

                {/* Right Side: Glassmorphic SaaS Cards */}
                <motion.div
                    className="relative z-10 w-full h-full lg:min-h-[550px] flex items-center justify-center mt-16 lg:mt-0 lg:justify-end"
                    variants={containerVariants}
                    initial="hidden"
                    animate={isInView ? "visible" : "hidden"}
                >
                    <div className="relative w-full max-w-[440px]">
                        {/* Decorative background blurs for the cards */}
                        <div className="absolute top-0 -right-4 w-64 h-64 bg-[var(--color-accent)]/10 rounded-full blur-[80px]"></div>
                        <div className="absolute -bottom-10 left-10 w-64 h-64 bg-purple-500/10 rounded-full blur-[80px]"></div>

                        {/* Top Card */}
                        <motion.div variants={cardVariants} className="craft-card relative bg-[#0C1017]/80 backdrop-blur-md border border-[#1e2532] p-8 md:p-10 rounded-2xl shadow-2xl mb-6 hover-lift glow-effect cursor-none">
                            <div className="text-[42px] md:text-[52px] font-sans font-bold text-white mb-2 leading-none">2,400<span className="text-[var(--color-accent)]">+</span></div>
                            <div className="text-[14px] font-sans text-[#666666] tracking-wide">Documents processed per millisecond</div>
                        </motion.div>

                        {/* Middle Card */}
                        <motion.div variants={cardVariants} className="craft-card relative bg-[#131116]/90 backdrop-blur-md border border-[#2a2232] p-8 md:p-10 rounded-2xl shadow-2xl mb-6 z-10 hover-lift glow-effect cursor-none">
                            <div className="flex items-center justify-between mb-8">
                                <div className="w-10 h-10 rounded-full bg-[#1c1824] border border-[#3b2a4d] flex items-center justify-center text-[#9b6dff]">
                                    <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="2" d="M5 13l4 4L19 7" /></svg>
                                </div>
                                <span className="text-[#9b6dff] text-[10px] uppercase tracking-widest font-bold bg-[#9b6dff]/10 px-3 py-1.5 rounded-full border border-[#9b6dff]/20">Verified</span>
                            </div>
                            <div className="text-[42px] md:text-[52px] font-sans font-bold text-white mb-2 leading-none">99.7<span className="text-[#9b6dff]">%</span></div>
                            <div className="text-[14px] font-sans text-[#666666] tracking-wide">Information retrieval accuracy rate</div>
                        </motion.div>

                        {/* Bottom Card */}
                        <motion.div variants={cardVariants} className="craft-card relative bg-[#0C1017]/80 backdrop-blur-md border border-[#1e2532] p-8 md:p-10 rounded-2xl shadow-2xl hover-lift glow-effect cursor-none">
                            <div className="flex items-center space-x-6 mb-8">
                                <div className="w-[52px] h-[52px] rounded-2xl bg-[#161a22] border border-[#252c3b] flex items-center justify-center text-[#888888]">
                                    <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth="1.5" d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" /></svg>
                                </div>
                                <div>
                                    <div className="text-[15px] font-sans font-bold text-white mb-1">SOC2 Type II</div>
                                    <div className="text-[11px] font-sans text-[#666666] tracking-[0.15em] uppercase">CERTIFIED</div>
                                </div>
                            </div>
                            <div className="text-[14px] font-sans text-[#666666] leading-relaxed mt-2">Built securely inside your existing infrastructure, never leaking data to public webs.</div>
                        </motion.div>
                    </div>
                </motion.div>
            </div>
        </section>
    );
}
