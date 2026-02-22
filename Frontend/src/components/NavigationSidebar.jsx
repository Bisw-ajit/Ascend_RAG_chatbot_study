import React, { useEffect, useState } from 'react';


export default function NavigationSidebar() {
    const [activeSection, setActiveSection] = useState(0);

    useEffect(() => {
        const handleScroll = () => {
            const sections = document.querySelectorAll('[data-section]');
            let currentIdx = 0;
            sections.forEach((sec, idx) => {
                const top = sec.getBoundingClientRect().top;
                if (top < window.innerHeight / 2) {
                    currentIdx = idx;
                }
            });
            setActiveSection(currentIdx);
        };
        window.addEventListener('scroll', handleScroll);
        return () => window.removeEventListener('scroll', handleScroll);
    }, []);

    const items = [
        { label: "01 ARCHITECTURE", id: "section-philosophy" },
        { label: "02 CAPABILITIES", id: "section-curriculum" },
        { label: "03 IMPACT", id: "section-impact" }
    ];

    const scrollTo = (id) => {
        const el = document.getElementById(id);
        if (el) {
            el.scrollIntoView({ behavior: 'smooth' });
        }
    };

    return (
        <div className="fixed left-6 md:left-12 top-1/2 -translate-y-1/2 z-[100] hidden md:flex flex-col space-y-8 mix-blend-difference text-white pointer-events-auto">
            {items.map((item, index) => (
                <div
                    key={index}
                    onClick={() => scrollTo(item.id)}
                    className="flex items-center cursor-pointer group"
                >
                    <div className="relative w-4 h-full flex items-center justify-center mr-4">
                        <div className={`w-0.5 transition-all duration-500 bg-white ${activeSection === index ? 'h-12' : 'h-3 group-hover:h-6 opacity-30 group-hover:opacity-100'}`} />
                    </div>
                    <span className={`text-[12px] font-sans font-bold uppercase tracking-[0.15em] transition-all duration-500 whitespace-nowrap overflow-hidden ${activeSection === index ? 'opacity-100 max-w-xs' : 'opacity-0 max-w-0 group-hover:opacity-50 group-hover:max-w-xs'}`}>
                        {item.label}
                    </span>
                </div>
            ))}
        </div>
    );
}
