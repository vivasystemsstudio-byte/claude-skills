"use client";

import { useEffect, useRef } from "react";

type Star = {
  x: number;
  y: number;
  r: number;
  base: number;
  speed: number;
  phase: number;
  depth: number;
};

/**
 * Canvas starfield. Density scales with viewport area so the field reads the
 * same on a laptop and an ultrawide. Stars breathe slowly and drift a couple
 * of pixels against the pointer for depth.
 *
 * Honours prefers-reduced-motion: the field is painted once and left alone.
 */
export default function Starfield({ density = 0.00016 }: { density?: number }) {
  const ref = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = ref.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    let stars: Star[] = [];
    let width = 0;
    let height = 0;
    let frame = 0;
    const pointer = { x: 0, y: 0 };
    const eased = { x: 0, y: 0 };

    const build = () => {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const rect = canvas.getBoundingClientRect();
      width = rect.width;
      height = rect.height;
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

      const count = Math.round(width * height * density);
      stars = Array.from({ length: count }, () => {
        const depth = Math.random();
        return {
          x: Math.random() * width,
          y: Math.random() * height,
          r: 0.25 + Math.random() * (depth > 0.86 ? 1.15 : 0.6),
          base: 0.18 + Math.random() * 0.72,
          speed: 0.4 + Math.random() * 1.5,
          phase: Math.random() * Math.PI * 2,
          depth,
        };
      });
    };

    const paint = (t: number) => {
      ctx.clearRect(0, 0, width, height);
      eased.x += (pointer.x - eased.x) * 0.05;
      eased.y += (pointer.y - eased.y) * 0.05;

      for (const s of stars) {
        const twinkle = reduced
          ? 1
          : 0.72 + 0.28 * Math.sin(t * 0.0009 * s.speed + s.phase);
        const alpha = Math.min(1, s.base * twinkle);
        const px = s.x + eased.x * s.depth * 14;
        const py = s.y + eased.y * s.depth * 14;

        ctx.beginPath();
        ctx.arc(px, py, s.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(233, 238, 255, ${alpha})`;
        ctx.fill();

        // The brightest few get a soft bloom so the field isn't uniform.
        if (s.depth > 0.94) {
          ctx.beginPath();
          ctx.arc(px, py, s.r * 4.5, 0, Math.PI * 2);
          ctx.fillStyle = `rgba(190, 205, 255, ${alpha * 0.09})`;
          ctx.fill();
        }
      }
    };

    const loop = (t: number) => {
      paint(t);
      frame = requestAnimationFrame(loop);
    };

    const onPointer = (e: PointerEvent) => {
      pointer.x = (e.clientX / window.innerWidth - 0.5) * 2;
      pointer.y = (e.clientY / window.innerHeight - 0.5) * 2;
    };

    build();
    if (reduced) {
      paint(0);
    } else {
      frame = requestAnimationFrame(loop);
      window.addEventListener("pointermove", onPointer, { passive: true });
    }

    const observer = new ResizeObserver(() => {
      build();
      if (reduced) paint(0);
    });
    observer.observe(canvas);

    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("pointermove", onPointer);
      observer.disconnect();
    };
  }, [density]);

  return (
    <canvas
      ref={ref}
      aria-hidden="true"
      className="pointer-events-none absolute inset-0 h-full w-full"
    />
  );
}
