import React from 'react';

export default function Newsletter() {
    return (
        <section className="py-32 px-6 md:px-12 bg-black text-white relative z-20 flex justify-center text-center">
            <div className="w-full max-w-4xl mx-auto my-16">
                <h2 className="text-5xl md:text-[80px] font-serif font-bold mb-8 leading-[1]">
                    STAY AHEAD.
                </h2>
                <p className="text-[17px] font-sans font-light text-[#888888] max-w-xl mx-auto mb-16 leading-[1.8]">
                    Get curriculum drops, insights, and exclusive content delivered directly to you. No fluff, no heaviness. Just precise ideas.
                </p>

                <form className="max-w-xl mx-auto flex flex-col sm:flex-row gap-0 group border-b border-[#333333] pb-4 hover:border-white transition-colors duration-500">
                    <input
                        type="email"
                        placeholder="Enter your email address"
                        className="flex-1 bg-transparent px-4 py-3 md:py-4 text-[15px] text-white placeholder-[#555555] focus:outline-none w-full font-light"
                        required
                    />
                    <button
                        type="submit"
                        className="text-[13px] font-bold tracking-[0.2em] uppercase text-[#888888] group-hover:text-white px-4 py-3 whitespace-nowrap transition-colors duration-300 flex items-center group-hover:translate-x-2"
                    >
                        SUBSCRIBE <span className="ml-3 font-serif italic font-normal text-lg">→</span>
                    </button>
                </form>
            </div>
        </section>
    );
}
