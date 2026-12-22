"use client";

import { useEffect, useRef } from "react";
import * as THREE from "three";

/** Subtle floating orbs and leaves behind the hero. Pauses offscreen,
 *  renders a single still frame under prefers-reduced-motion. */
export function HeroCanvas() {
  const mountRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const mount = mountRef.current;
    if (!mount) return;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    const renderer = new THREE.WebGLRenderer({ alpha: true, antialias: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.75));
    mount.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 100);
    camera.position.z = 14;

    scene.add(new THREE.AmbientLight(0xfff4e0, 1.6));
    const sun = new THREE.DirectionalLight(0xffffff, 2.2);
    sun.position.set(5, 8, 6);
    scene.add(sun);

    const palette = [0x1d5c3f, 0x3f9e4d, 0xc25e2e, 0xe0a458, 0x7fb069];
    const shapes: { mesh: THREE.Mesh; speed: number; phase: number; baseY: number }[] = [];
    const orbGeo = new THREE.SphereGeometry(1, 40, 40);
    const leafGeo = new THREE.SphereGeometry(1, 24, 16);
    leafGeo.scale(1.5, 0.42, 0.16);

    for (let i = 0; i < 18; i++) {
      const isLeaf = i % 3 === 0;
      const mat = new THREE.MeshStandardMaterial({
        color: palette[i % palette.length],
        roughness: 0.45,
        metalness: 0.05,
        transparent: true,
        opacity: isLeaf ? 0.42 : 0.26,
      });
      const mesh = new THREE.Mesh(isLeaf ? leafGeo : orbGeo, mat);
      const s = isLeaf ? 0.26 + Math.random() * 0.36 : 0.16 + Math.random() * 0.42;
      mesh.scale.setScalar(s);
      mesh.position.set(
        (Math.random() - 0.5) * 18,
        (Math.random() - 0.5) * 8.5,
        -4 - Math.random() * 5,
      );
      mesh.rotation.set(Math.random() * 3, Math.random() * 3, Math.random() * 3);
      scene.add(mesh);
      shapes.push({
        mesh,
        speed: 0.25 + Math.random() * 0.55,
        phase: Math.random() * Math.PI * 2,
        baseY: mesh.position.y,
      });
    }

    let raf = 0;
    let running = true;
    const clock = new THREE.Clock();

    const resize = () => {
      const w = mount.clientWidth || 1;
      const h = mount.clientHeight || 1;
      renderer.setSize(w, h);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    };
    resize();
    const ro = new ResizeObserver(resize);
    ro.observe(mount);

    const renderFrame = () => {
      const t = clock.getElapsedTime();
      for (const s of shapes) {
        s.mesh.position.y = s.baseY + Math.sin(t * s.speed + s.phase) * 0.45;
        s.mesh.rotation.y += 0.0022 * s.speed;
        s.mesh.rotation.x += 0.0014 * s.speed;
      }
      renderer.render(scene, camera);
    };

    const loop = () => {
      if (!running) return;
      renderFrame();
      raf = requestAnimationFrame(loop);
    };

    if (reduced) {
      renderFrame();
    } else {
      const io = new IntersectionObserver(
        ([entry]) => {
          const was = running;
          running = entry.isIntersecting && !document.hidden;
          if (running && !was) loop();
          if (!running) cancelAnimationFrame(raf);
        },
        { threshold: 0.02 },
      );
      io.observe(mount);
      loop();
      const onVis = () => {
        running = !document.hidden;
        if (running) loop();
        else cancelAnimationFrame(raf);
      };
      document.addEventListener("visibilitychange", onVis);
      return () => {
        io.disconnect();
        document.removeEventListener("visibilitychange", onVis);
        cancelAnimationFrame(raf);
        ro.disconnect();
        renderer.dispose();
        mount.removeChild(renderer.domElement);
      };
    }
    return () => {
      ro.disconnect();
      renderer.dispose();
      mount.removeChild(renderer.domElement);
    };
  }, []);

  return (
    <div
      ref={mountRef}
      aria-hidden
      className="pointer-events-none absolute inset-0 overflow-hidden [&>canvas]:h-full [&>canvas]:w-full"
    />
  );
}
