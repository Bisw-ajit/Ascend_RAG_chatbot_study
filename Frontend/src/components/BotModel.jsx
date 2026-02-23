import React, { Suspense, useRef } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, useGLTF, Float, Environment } from '@react-three/drei';
import { useInView } from 'framer-motion';

// Kick off the GLB download immediately when this module loads —
// long before the user scrolls to the Philosophy section.
useGLTF.preload('/models/bot.glb');

function Model() {
    const { scene } = useGLTF('/models/bot.glb');
    return (
        <primitive
            object={scene}
            position={[0, -1.5, 0]}
            scale={1.5}
            rotation={[0, -Math.PI / 4, 0]}
        />
    );
}

export default function BotModel() {
    const containerRef = useRef(null);
    // Trigger immediately when even 1 pixel becomes visible
    const isInView = useInView(containerRef, { once: true, amount: 0 });

    return (
        <div ref={containerRef} className="w-full h-full relative cursor-grab active:cursor-grabbing">
            {/*
             * Always render the Canvas — never conditionally mount it.
             * Conditional mounting means the GLB decode + WebGL init happen
             * exactly when the user arrives, causing a visible pop-in.
             * Instead keep the Canvas mounted, reveal it via opacity only.
             */}
            <Canvas
                camera={{ position: [0, 0, 6], fov: 45 }}
                gl={{ antialias: true, alpha: true }}
                dpr={[1, 1.5]}
                className="pointer-events-auto will-change-transform"
                style={{
                    opacity: isInView ? 1 : 0,
                    transition: 'opacity 0.2s ease',
                }}
            >
                {/* Cinematic Lighting System */}
                <ambientLight intensity={0.5} color="#ffffff" />

                {/* Key Light (Blue/Accent) */}
                <directionalLight position={[5, 5, 5]} intensity={2} color="#0066FF" />

                {/* Fill Light (Purple/Secondary) */}
                <directionalLight position={[-5, 3, -5]} intensity={1.5} color="#8800ff" />

                {/* Rim Light */}
                <pointLight position={[0, -2, -6]} intensity={3} color="#ffffff" />

                <Suspense fallback={null}>
                    <Float speed={2} rotationIntensity={0.2} floatIntensity={1.5}>
                        <Model />
                    </Float>
                    <Environment preset="city" />
                </Suspense>

                <OrbitControls
                    enableZoom={false}
                    enablePan={false}
                    autoRotate={true}
                    autoRotateSpeed={1}
                    minPolarAngle={Math.PI / 3}
                    maxPolarAngle={Math.PI / 1.5}
                />
            </Canvas>
        </div>
    );
}
