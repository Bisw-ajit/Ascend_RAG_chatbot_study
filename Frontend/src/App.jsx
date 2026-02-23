import React, { useEffect, useRef, useState } from 'react';
import Lenis from 'lenis';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

import Loader from './components/Loader';

import Navbar from './components/Navbar';
import NavigationSidebar from './components/NavigationSidebar';
import Hero from './components/Hero';
import Philosophy from './components/Philosophy';
import Curriculum from './components/Curriculum';
import Craft from './components/Craft';
import Innovation from './components/Innovation';
import Community from './components/Community';
import Stats from './components/Stats';
import Newsletter from './components/Newsletter';
import Footer from './components/Footer';
import CustomCursor from './components/CustomCursor';

gsap.registerPlugin(ScrollTrigger);

function App() {
  const mainRef = useRef(null);
  const [showContent, setShowContent] = useState(false);

  useEffect(() => {
    // Initialize Lenis Smooth Scroll
    const lenis = new Lenis({
      duration: 1.5,
      easing: (t) => Math.min(1, 1.001 - Math.pow(2, -10 * t)),
      direction: 'vertical',
      smooth: true,
      smoothTouch: false,
      wheelMultiplier: 0.8,
    });

    lenis.on('scroll', ScrollTrigger.update);

    gsap.ticker.add((time) => {
      lenis.raf(time * 1000);
    });

    gsap.ticker.lagSmoothing(0);

    return () => {
      lenis.destroy();
      gsap.ticker.remove(lenis.raf);
    };
  }, []);

  return (
    <>
      {!showContent && <Loader onComplete={() => setShowContent(true)} />}
      
      {showContent && (
        <div ref={mainRef} className="relative w-full bg-[#0a0a0a] text-white font-sans antialiased text-base">
          <CustomCursor />

          <Navbar />
          <NavigationSidebar />

          <main>
            {/* Section 01 */}
            <Hero />

            {/* Section 02 */}
            <Philosophy />

            <Curriculum />

            <Craft />

            <Innovation />

            <Community />

            <Stats />

            <Newsletter />
          </main>

          <Footer />
        </div>
      )}
    </>
  );
}

export default App;
