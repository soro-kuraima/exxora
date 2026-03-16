"use client";

import { useRef, useMemo } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import * as THREE from "three";

function FloatingOrbs() {
  const meshRef = useRef<THREE.InstancedMesh>(null);
  const count = 40;

  const { positions, scales, speeds, offsets } = useMemo(() => {
    const pos = new Float32Array(count * 3);
    const scl = new Float32Array(count);
    const spd = new Float32Array(count);
    const off = new Float32Array(count);
    for (let i = 0; i < count; i++) {
      pos[i * 3] = (Math.random() - 0.5) * 20;
      pos[i * 3 + 1] = (Math.random() - 0.5) * 12;
      pos[i * 3 + 2] = (Math.random() - 0.5) * 10 - 3;
      scl[i] = Math.random() * 0.3 + 0.08;
      spd[i] = Math.random() * 0.3 + 0.1;
      off[i] = Math.random() * Math.PI * 2;
    }
    return { positions: pos, scales: scl, speeds: spd, offsets: off };
  }, []);

  const dummy = useMemo(() => new THREE.Object3D(), []);

  useFrame(({ clock }) => {
    if (!meshRef.current) return;
    const t = clock.getElapsedTime();
    for (let i = 0; i < count; i++) {
      const x = positions[i * 3] + Math.sin(t * speeds[i] + offsets[i]) * 0.8;
      const y = positions[i * 3 + 1] + Math.cos(t * speeds[i] * 0.7 + offsets[i]) * 0.6;
      const z = positions[i * 3 + 2];
      dummy.position.set(x, y, z);
      const s = scales[i] * (1 + Math.sin(t * speeds[i] * 0.5 + offsets[i]) * 0.3);
      dummy.scale.setScalar(s);
      dummy.updateMatrix();
      meshRef.current.setMatrixAt(i, dummy.matrix);
    }
    meshRef.current.instanceMatrix.needsUpdate = true;
  });

  return (
    <instancedMesh ref={meshRef} args={[undefined, undefined, count]}>
      <sphereGeometry args={[1, 16, 16]} />
      <meshStandardMaterial
        color="#00ffff"
        transparent
        opacity={0.06}
        roughness={0.9}
        metalness={0.1}
      />
    </instancedMesh>
  );
}

function WavePlane() {
  const meshRef = useRef<THREE.Mesh>(null);
  const geo = useMemo(() => new THREE.PlaneGeometry(30, 15, 80, 40), []);

  useFrame(({ clock }) => {
    if (!meshRef.current) return;
    const t = clock.getElapsedTime();
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const y = pos.getY(i);
      const wave1 = Math.sin(x * 0.3 + t * 0.4) * 0.15;
      const wave2 = Math.cos(y * 0.4 + t * 0.3) * 0.1;
      const wave3 = Math.sin((x + y) * 0.2 + t * 0.5) * 0.08;
      pos.setZ(i, wave1 + wave2 + wave3);
    }
    pos.needsUpdate = true;
  });

  return (
    <mesh ref={meshRef} geometry={geo} rotation={[-Math.PI / 3, 0, 0]} position={[0, -4, -5]}>
      <meshStandardMaterial
        color="#00ffff"
        wireframe
        transparent
        opacity={0.04}
      />
    </mesh>
  );
}

export function AnimatedBackground() {
  return (
    <div className="pointer-events-none fixed inset-0 -z-10">
      <Canvas
        camera={{ position: [0, 0, 8], fov: 60 }}
        dpr={[1, 1.5]}
        gl={{ antialias: true, alpha: true }}
        style={{ background: "transparent" }}
      >
        <ambientLight intensity={0.4} />
        <pointLight position={[5, 5, 5]} intensity={0.3} color="#00ffff" />
        <pointLight position={[-5, -3, 3]} intensity={0.2} color="#60effb" />
        <FloatingOrbs />
        <WavePlane />
      </Canvas>
    </div>
  );
}
