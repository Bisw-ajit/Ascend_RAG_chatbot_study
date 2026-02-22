import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
export default function CustomCursor() {
    const [mousePosition, setMousePosition] = useState({ x: -100, y: -100 });
    const [isHovering, setIsHovering] = useState(false);

    useEffect(() => {
        const updateMousePosition = (e) => {
            // Use requestAnimationFrame for smoother performance
            requestAnimationFrame(() => {
                setMousePosition({ x: e.clientX, y: e.clientY });
            });
        };

        const handleMouseOver = (e) => {
            const target = e.target;
            if (
                target.tagName.toLowerCase() === 'button' ||
                target.tagName.toLowerCase() === 'a' ||
                target.closest('button') ||
                target.closest('a') ||
                target.classList.contains('cursor-pointer') ||
                target.classList.contains('hover-lift') ||
                target.closest('.hover-lift')
            ) {
                setIsHovering(true);
            } else {
                setIsHovering(false);
            }
        };

        window.addEventListener('mousemove', updateMousePosition);
        window.addEventListener('mouseover', handleMouseOver);

        return () => {
            window.removeEventListener('mousemove', updateMousePosition);
            window.removeEventListener('mouseover', handleMouseOver);
        };
    }, []);

    const variants = {
        default: {
            x: mousePosition.x - 16,
            y: mousePosition.y - 16,
            scale: 1,
            opacity: 0.8,
        },
        hover: {
            x: mousePosition.x - 16,
            y: mousePosition.y - 16,
            scale: 1.5,
            opacity: 1,
            backgroundColor: 'rgba(255, 255, 255, 0.1)',
            border: '1px solid rgba(255, 255, 255, 0.5)',
            mixBlendMode: 'difference',
        }
    };

    // Hide cursor on touch devices
    if (typeof window !== 'undefined' && 'ontouchstart' in window) {
        return null;
    }

    return (
        <>
            {/* Main Cursor Dot */}
            <motion.div
                className="fixed top-0 left-0 w-8 h-8 rounded-full pointer-events-none z-[9999] bg-[var(--color-accent)] mix-blend-screen shadow-[0_0_20px_rgba(0,102,255,0.6)]"
                variants={variants}
                animate={isHovering ? "hover" : "default"}
                transition={{
                    type: "spring",
                    stiffness: 800,
                    damping: 28,
                    mass: 0.1
                }}
                style={{
                    border: '1px solid rgba(0, 102, 255, 0.8)',
                }}
            />
            {/* Trailing Glow Container */}
            <motion.div
                className="fixed top-0 left-0 w-24 h-24 rounded-full pointer-events-none z-[9998] bg-[var(--color-accent)] opacity-10 blur-xl mix-blend-screen"
                animate={{
                    x: mousePosition.x - 48,
                    y: mousePosition.y - 48,
                    scale: isHovering ? 1.5 : 1,
                    opacity: isHovering ? 0.2 : 0.1
                }}
                transition={{
                    type: "spring",
                    stiffness: 200,
                    damping: 30,
                    mass: 0.8
                }}
            />
        </>
    );
}
