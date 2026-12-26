import { useEffect, useRef } from "react";

const INTERACT_RADIUS = 130;

export default function Snow() {
  const canvasRef = useRef(null);

  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    const canvas = canvasRef.current;
    const ctx = canvas.getContext("2d");
    const mouse = { x: -9999, y: -9999 };
    let width = 0;
    let height = 0;
    let flakes = [];
    let frame;

    function makeFlake(anywhere) {
      const r = Math.random() * 2 + 0.8;
      return {
        x: Math.random() * width,
        y: anywhere ? Math.random() * height : -10,
        r,
        speed: r * 0.22 + 0.25,
        phase: Math.random() * Math.PI * 2,
        sway: Math.random() * 0.012 + 0.004,
        vx: 0,
        vy: 0,
        alpha: 0.2 + r * 0.14,
      };
    }

    function resize() {
      const dpr = window.devicePixelRatio || 1;
      width = window.innerWidth;
      height = window.innerHeight;
      canvas.width = width * dpr;
      canvas.height = height * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const count = Math.min(170, Math.floor((width * height) / 12000));
      flakes = Array.from({ length: count }, () => makeFlake(true));
    }

    function tick() {
      ctx.clearRect(0, 0, width, height);
      for (const f of flakes) {
        f.phase += f.sway;

        const dx = f.x - mouse.x;
        const dy = f.y - mouse.y;
        const dist = Math.hypot(dx, dy);
        if (dist < INTERACT_RADIUS && dist > 0.01) {
          const force = (INTERACT_RADIUS - dist) / INTERACT_RADIUS;
          f.vx += (dx / dist) * force * 0.8;
          f.vy += (dy / dist) * force * 0.5;
        }
        f.vx *= 0.93;
        f.vy *= 0.93;

        f.x += Math.sin(f.phase) * 0.35 + f.vx;
        f.y += f.speed + f.vy;

        if (f.y > height + 10 || f.y < -60 || f.x < -30 || f.x > width + 30) {
          Object.assign(f, makeFlake(false));
        }

        ctx.beginPath();
        ctx.arc(f.x, f.y, f.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(228, 227, 223, ${f.alpha})`;
        ctx.fill();
      }
      frame = requestAnimationFrame(tick);
    }

    function onMove(e) {
      mouse.x = e.clientX;
      mouse.y = e.clientY;
    }
    function onLeave() {
      mouse.x = -9999;
      mouse.y = -9999;
    }

    resize();
    tick();
    window.addEventListener("resize", resize);
    window.addEventListener("pointermove", onMove);
    document.documentElement.addEventListener("mouseleave", onLeave);

    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("resize", resize);
      window.removeEventListener("pointermove", onMove);
      document.documentElement.removeEventListener("mouseleave", onLeave);
    };
  }, []);

  return <canvas ref={canvasRef} className="snow" aria-hidden="true" />;
}