'use client'

import React, { useEffect, useState, useMemo } from 'react'
import { motion } from 'framer-motion'
import { useTheme } from 'next-themes'

interface Bubble {
    id: number
    size: number
    x: number
    y: number
    duration: number
    delay: number
}

export default function LiquidBackground() {
    const [mounted, setMounted] = useState(false)
    const { theme } = useTheme()

    useEffect(() => {
        setMounted(true)
    }, [])

    // Generate random bubbles with stable coordinates and sizes
    const bubbles: Bubble[] = useMemo(() => {
        return Array.from({ length: 15 }).map((_, i) => ({
            id: i,
            size: Math.random() * 150 + 50,
            x: Math.random() * 100,
            y: Math.random() * 100,
            duration: Math.random() * 20 + 10,
            delay: Math.random() * 5,
        }))
    }, [])

    const isDark = mounted && theme === 'dark'

    // Colors based on theme
    const getGradientColor = (index: number) => {
        const lightColors = [
            'rgba(147, 197, 253, 0.4)', // blue-300
            'rgba(134, 239, 172, 0.4)', // green-300
            'rgba(216, 180, 254, 0.4)', // purple-300
            'rgba(249, 168, 212, 0.4)', // pink-300
        ]
        const darkColors = [
            'rgba(30, 64, 175, 0.3)',   // blue-800
            'rgba(17, 94, 89, 0.3)',    // teal-800
            'rgba(88, 28, 135, 0.3)',   // purple-800
            'rgba(159, 18, 57, 0.3)',   // rose-800
        ]
        const palette = isDark ? darkColors : lightColors
        return palette[index % palette.length]
    }

    if (!mounted) {
        // Return a stable empty placeholder until mounted to avoid hydration mismatch
        return (
            <div className="fixed inset-0 overflow-hidden pointer-events-none -z-10 bg-gradient-to-br from-[#e8eef5] via-[#f0f2f7] to-[#e8eaf5] dark:from-slate-900 dark:via-slate-800 dark:to-slate-900 transition-colors" />
        )
    }

    return (
        <div className="fixed inset-0 overflow-hidden pointer-events-none -z-10 bg-gradient-to-br from-[#e8eef5] via-[#f0f2f7] to-[#e8eaf5] dark:from-slate-900 dark:via-slate-800 dark:to-slate-900 transition-colors">

            {/* SVG filter for liquid/gooey effect */}
            <svg className="hidden">
                <defs>
                    <filter id="goo">
                        <feGaussianBlur in="SourceGraphic" stdDeviation="10" result="blur" />
                        <feColorMatrix
                            in="blur"
                            mode="matrix"
                            values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 18 -8"
                            result="goo"
                        />
                        <feBlend in="SourceGraphic" in2="goo" />
                    </filter>
                </defs>
            </svg>

            {/* Bubbles Container */}
            <div
                className="absolute inset-0 w-full h-full opacity-60"
                style={{ filter: 'url(#goo)' }}
            >
                {bubbles.map((bubble, i) => (
                    <motion.div
                        key={bubble.id}
                        className="absolute rounded-full"
                        style={{
                            width: bubble.size,
                            height: bubble.size,
                            left: `${bubble.x}%`,
                            top: `${bubble.y}%`,
                            background: getGradientColor(i),
                        }}
                        animate={{
                            x: [
                                0,
                                (Math.random() - 0.5) * 400,
                                (Math.random() - 0.5) * 400,
                                0,
                            ],
                            y: [
                                0,
                                (Math.random() - 0.5) * 400,
                                (Math.random() - 0.5) * 400,
                                0,
                            ],
                            scale: [1, 1.2, 0.8, 1],
                        }}
                        transition={{
                            duration: bubble.duration,
                            repeat: Infinity,
                            repeatType: 'reverse',
                            ease: 'easeInOut',
                            delay: bubble.delay,
                        }}
                    />
                ))}

                {/* Dynamic moving gradients to create liquid flows */}
                <motion.div
                    className="absolute w-[60vw] h-[60vw] rounded-full blur-[100px] mix-blend-multiply dark:mix-blend-screen opacity-50"
                    style={{ background: getGradientColor(0) }}
                    animate={{
                        x: ['-20vw', '40vw', '-20vw'],
                        y: ['-10vh', '50vh', '-10vh'],
                    }}
                    transition={{ duration: 25, repeat: Infinity, ease: 'linear' }}
                />
                <motion.div
                    className="absolute right-0 bottom-0 w-[50vw] h-[50vw] rounded-full blur-[100px] mix-blend-multiply dark:mix-blend-screen opacity-40"
                    style={{ background: getGradientColor(2) }}
                    animate={{
                        x: ['20vw', '-40vw', '20vw'],
                        y: ['10vh', '-50vh', '10vh'],
                    }}
                    transition={{ duration: 20, repeat: Infinity, ease: 'linear' }}
                />
            </div>
        </div>
    )
}
