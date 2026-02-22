import React, { useRef } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { motion, useInView } from 'framer-motion';

gsap.registerPlugin(ScrollTrigger);

const team = [
    {
        id: 1,
        name: 'BISWAJIT BEHERA',
        roll: '23CSEAIML086',
        semester: '6TH',
        dept: 'CSE(AIML)',
        initials: 'BB',
        image: '/images/biswajit.png'
    },
    {
        id: 2,
        name: 'ASHUTOSH DAS',
        roll: '23CSEAIML101',
        semester: '6TH',
        dept: 'CSE(AIML)',
        initials: 'AD',
        image: '/images/ashutosh.png'
    },
    {
        id: 3,
        name: 'SUBHANKAR MOHANTA',
        roll: '23CSE323',
        semester: '6TH',
        dept: 'CSE',
        initials: 'SM',
        image: '/images/subham.png'
    },
    {
        id: 4,
        name: 'SUPRIYA BEHERA',
        roll: '23CSE458',
        semester: '6TH',
        dept: 'CSE',
        initials: 'SB',
        image: '/images/supriya.png'
    }
];

export default function Community() {
    const containerRef = useRef(null);
    const isInView = useInView(containerRef, { once: true, amount: 0.1 });

    const containerVariants = {
        hidden: { opacity: 0 },
        visible: {
            opacity: 1,
            transition: {
                staggerChildren: 0.15
            }
        }
    };

    const cardVariants = {
        hidden: { opacity: 0, y: 40 },
        visible: { opacity: 1, y: 0, transition: { duration: 0.8, ease: "easeOut" } }
    };

    return (
        <section
            ref={containerRef}
            id="section-team"
            className="relative z-20 py-32 px-6 md:px-12 bg-[#0a0e17] text-white overflow-hidden"
        >
            <div className="container mx-auto relative z-10">
                {/* Section Header */}
                <div className="mb-16 max-w-2xl">
                    <div className="text-[12px] uppercase tracking-[0.15em] mb-4 text-[var(--color-accent)] font-bold">
                        OUR PEOPLE
                    </div>
                    <h2 className="text-4xl md:text-5xl font-sans font-bold text-white tracking-tight mb-4">
                        Our Team
                    </h2>
                    <p className="text-[17px] font-sans text-[#a0a0a0] leading-relaxed">
                        Diverse skills spanning AI, Backend, and Education
                    </p>
                </div>

                {/* Team Grid */}
                <motion.div
                    className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 md:gap-8"
                    variants={containerVariants}
                    initial="hidden"
                    animate={isInView ? "visible" : "hidden"}
                >
                    {team.map((member) => (
                        <motion.div
                            key={member.id}
                            variants={cardVariants}
                            className="team-card bg-[#0C1017] rounded-3xl border border-[#1e2532] overflow-hidden hover:shadow-[0_20px_40px_rgba(0,102,255,0.08)] hover:border-[var(--color-accent)]/30 hover:-translate-y-2 transition-all duration-500 group flex flex-col backdrop-blur-sm hover-lift cursor-none"
                        >
                            {/* Image Placeholder */}
                            <div className="w-full aspect-square bg-[#111933] relative overflow-hidden flex items-center justify-center border-b border-white/5 group-hover:shadow-inner transition-shadow duration-500">
                                {/* Subtle SaaS Background gradient for the image area */}
                                <div className="absolute inset-0 bg-gradient-to-br from-[#111933] to-[#0a0e17] opacity-80 group-hover:scale-105 transition-transform duration-700"></div>

                                {/* Placeholder Initials (shown behind the image or when image fails) */}
                                <div className="absolute z-10 text-6xl font-sans font-bold text-white/5 group-hover:text-[var(--color-accent)]/20 transition-colors duration-500 pointer-events-none">
                                    {member.initials}
                                </div>

                                {/* Member Image */}
                                {member.image && (
                                    <img
                                        src={member.image}
                                        alt={member.name}
                                        className="absolute inset-0 w-full h-full object-cover z-20 group-hover:scale-105 transition-transform duration-700 opacity-90 group-hover:opacity-100"
                                        onError={(e) => {
                                            e.target.style.display = 'none';
                                        }}
                                    />
                                )}
                            </div>

                            {/* Info Section */}
                            <div className="p-6 md:p-8 flex flex-col space-y-2 bg-[#0C1017] flex-1">
                                <div className="text-[13px] font-sans font-bold text-white mb-2 uppercase tracking-wide">
                                    NAME - <span className="text-[var(--color-accent)]">{member.name}</span>
                                </div>
                                <div className="text-[11px] font-sans text-[#888888] tracking-widest uppercase mb-1">
                                    ROLL NO - {member.roll}
                                </div>
                                <div className="text-[11px] font-sans text-[#888888] tracking-widest uppercase mb-1">
                                    SEMESTER - {member.semester}
                                </div>
                                <div className="text-[11px] font-sans text-[#888888] tracking-widest uppercase">
                                    DEPT - {member.dept}
                                </div>
                            </div>
                        </motion.div>
                    ))}
                </motion.div>
            </div>
        </section>
    );
}
