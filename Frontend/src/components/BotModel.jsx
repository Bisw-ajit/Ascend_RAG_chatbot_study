import React, { Suspense, useRef } from 'react';
import { Canvas } from '@react-three/fiber';
import { OrbitControls, useGLTF, Float, Environment, Bvh } from '@react-three/drei';
import { useInView } from 'framer-motion';

function Model() {
    // Attempt to load the user's model from public/models/bot.glb
    // useGLTF will auto-suspend while loading
    const { scene } = useGLTF('/models/bot.glb');

    return (
        <primitive
            object={scene}
            position={[0, -1.5, 0]} // Adjusted slightly down to center common model origins
            scale={1.5}             // Base scale, can be adjusted based on the actual model size
            rotation={[0, -Math.PI / 4, 0]} // Slight angle for default rotation
        />
    );
}

export default function BotModel() {
    const containerRef = useRef(null);
    const isInView = useInView(containerRef, { once: false, amount: 0.1 });

    return (
        <div ref={containerRef} className="w-full h-full relative cursor-grab active:cursor-grabbing">
            {/* Only load and render the heavy 3D canvas when the philosophy section is in view */}
            {isInView && (
                <Canvas
                    camera={{
                        position: [0, 0, 6],
                        fov: 45
                    }}
                    gl={{ antialias: true, alpha: true }}
                    dpr={[1, 1.5]} // Cap pixel ratio to save GPU
                    className="pointer-events-auto will-change-transform"
                >
                    {/* Cinematic Lighting System */}
                    <ambientLight intensity={0.5} color="#ffffff" />

                    {/* Key Light (Blue/Accent) */}
                    <directionalLight
                        position={[5, 5, 5]}
                        intensity={2}
                        color="#0066FF"
                    />

                    {/* Fill Light (Purple/Secondary) */}
                    <directionalLight
                        position={[-5, 3, -5]}
                        intensity={1.5}
                        color="#8800ff"
                    />

                    {/* Backlight / Rim Light */}
                    <pointLight
                        position={[0, -2, -6]}
                        intensity={3}
                        color="#ffffff"
                    />

                    <Suspense fallback={null}>
                        {/* Float makes the 3D model hover naturally */}
                        <Float speed={2} rotationIntensity={0.2} floatIntensity={1.5}>
                            <Model />
                        </Float>

                        {/* Provides realistic environment reflections for metallic/glossy materials */}
                        <Environment preset="city" />
                    </Suspense>

                    {/* Mouse interaction controls */}
                    <OrbitControls
                        enableZoom={false} // Disable zoom so users don't break the page scroll
                        enablePan={false}
                        autoRotate={true}
                        autoRotateSpeed={1}
                        minPolarAngle={Math.PI / 3} // Restrict up/down rotation to look better
                        maxPolarAngle={Math.PI / 1.5}
                    />
                </Canvas>
            )}
        </div>
    );
}
