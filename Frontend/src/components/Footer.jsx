import React from 'react';

export default function Footer() {
    return (
        <footer className="bg-[#050510] border-t border-white/5 py-20 px-6 md:px-12 text-[#888888] relative z-20 font-sans tracking-wide">
            <div className="container mx-auto flex flex-col pt-12">
                <div className="text-3xl font-serif font-bold text-white tracking-widest uppercase mb-16 drop-shadow-[0_0_15px_rgba(255,255,255,0.1)]">
                    ASCEND AI
                </div>

                <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-10 mb-16 border-b border-white/5 pb-16 w-full">
                    <ul className="flex flex-wrap gap-8 text-[12px] font-bold tracking-[0.15em] uppercase text-[#cccccc]">
                        <li><a href="#" className="hover:text-[var(--color-accent)] transition-colors">Features</a></li>
                        <li><a href="#" className="hover:text-[var(--color-accent)] transition-colors">Architecture</a></li>
                        <li><a href="#" className="hover:text-[var(--color-accent)] transition-colors">Use Cases</a></li>
                        <li><a href="#" className="hover:text-[var(--color-accent)] transition-colors">Integration</a></li>
                        <li><a href="#" className="hover:text-[var(--color-accent)] transition-colors">Docs</a></li>
                    </ul>
                </div>

                <div className="flex flex-col md:flex-row justify-between items-center text-[12px] font-light text-[#555]">
                    <div className="mb-6 md:mb-0">
                        &copy; {new Date().getFullYear()} ASCEND AI. <span className="font-serif italic ml-1">Engineered for Accuracy.</span>
                    </div>
                    <div className="flex space-x-8 uppercase tracking-[0.15em] font-normal">
                        <a href="#" className="hover:text-white transition-colors">Privacy</a>
                        <a href="#" className="hover:text-white transition-colors">Terms</a>
                        <a href="#" className="hover:text-white transition-colors">Twitter</a>
                        <a href="#" className="hover:text-white transition-colors">LinkedIn</a>
                    </div>
                </div>
            </div>
        </footer>
    );
}
