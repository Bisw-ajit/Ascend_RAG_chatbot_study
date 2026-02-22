import React, { useEffect, useState } from 'react';


export default function Navbar() {
    const [scrolled, setScrolled] = useState(false);

    useEffect(() => {
        const handleScroll = () => setScrolled(window.scrollY > 80);
        window.addEventListener('scroll', handleScroll);
        return () => window.removeEventListener('scroll', handleScroll);
    }, []);

    return (
        <nav className={`fixed w-full z-[100] transition-all duration-300 pointer-events-auto ${scrolled ? 'bg-[#050510]/90 backdrop-blur-lg py-4 border-b border-white/5 shadow-2xl text-white' : 'bg-transparent py-8 text-white'} mix-blend-difference`}>            <div className="container mx-auto px-6 md:px-12 flex justify-between items-center">
            <div className="cursor-pointer flex items-center h-12 space-x-3">
                <img src="/logo.png" alt="ASCEND AI Logo" className="h-full w-auto object-contain" onError={(e) => { e.target.style.display = 'none'; }} />
                <span className="text-xl md:text-2xl font-bold font-sans tracking-wide text-white">Ascent AI</span>
            </div>
            <ul className="hidden md:flex space-x-10 text-[13px] font-sans font-medium uppercase tracking-[0.15em]">
                <li className="hover:text-[var(--color-accent)] cursor-pointer transition-colors duration-200">Features</li>
                <li className="hover:text-[var(--color-accent)] cursor-pointer transition-colors duration-200">Architecture</li>
                <li className="hover:text-[var(--color-accent)] cursor-pointer transition-colors duration-200">Use Cases</li>
                <li className="hover:text-[var(--color-accent)] cursor-pointer transition-colors duration-200">Integration</li>
                <li className="hover:text-[var(--color-accent)] cursor-pointer transition-colors duration-200">Docs</li>
            </ul>
            <div className="flex items-center space-x-6">
                <button aria-label="Search" className="hover:text-[var(--color-accent)] transition-colors">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <circle cx="11" cy="11" r="8"></circle>
                        <line x1="21" y1="21" x2="16.65" y2="16.65"></line>
                    </svg>
                </button>
                <button
                    onClick={() => window.location.href = 'http://localhost:3000'}
                    className="hidden md:block bg-white text-black hover:bg-[var(--color-accent)] hover:text-white px-6 py-2 rounded-full text-[13px] font-bold uppercase tracking-[0.15em] transition-all duration-300 shadow-[0_0_15px_rgba(255,255,255,0.1)]"
                >
                    Try Demo
                </button>
            </div>
        </div>
        </nav>
    );
}
