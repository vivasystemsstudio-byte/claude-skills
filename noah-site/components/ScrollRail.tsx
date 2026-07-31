"use client";

import { useEffect, useState } from "react";
import { site } from "@/lib/site";
import { ChevronDown } from "./Icons";

/**
 * Left-hand section rail from the concept: 01–04, a hairline spine, and a
 * SCROLL cue. Fades away once the hero has been passed so it never fights the
 * panels below.
 */
export default function ScrollRail() {
  const [active, setActive] = useState(0);
  const [visible, setVisible] = useState(true);

  useEffect(() => {
    const targets = site.rail
      .map((r) => document.querySelector(r.href))
      .filter((el): el is Element => Boolean(el));

    if (targets.length === 0) return;

    const observer = new IntersectionObserver(
      (entries) => {
        const seen = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
        if (!seen) return;
        const index = site.rail.findIndex((r) => r.href === `#${seen.target.id}`);
        if (index >= 0) setActive(index);
      },
      { rootMargin: "-40% 0px -40% 0px", threshold: [0, 0.25, 0.6, 1] },
    );

    targets.forEach((t) => observer.observe(t));
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    const onScroll = () => setVisible(window.scrollY < window.innerHeight * 0.65);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  return (
    <div
      className={`fixed left-6 top-1/2 z-40 hidden -translate-y-1/2 transition-opacity duration-700 lg:block xl:left-10 ${
        visible ? "opacity-100" : "pointer-events-none opacity-0"
      }`}
    >
      <ul className="flex flex-col gap-6">
        {site.rail.map((item, i) => {
          const isActive = i === active;
          return (
            <li key={item.index} className="flex items-center gap-3">
              <span
                className={`h-1.5 w-1.5 rounded-full border border-ink transition-all duration-500 ${
                  isActive ? "bg-ink opacity-100" : "bg-transparent opacity-0"
                }`}
              />
              <a
                href={item.href}
                aria-label={item.label}
                aria-current={isActive ? "true" : undefined}
                className={`text-[0.72rem] tabular-nums transition-colors duration-500 ${
                  isActive ? "text-ink" : "text-dust hover:text-mist"
                }`}
                style={{ letterSpacing: "0.1em" }}
              >
                {item.index}
              </a>
            </li>
          );
        })}
      </ul>

      {/* spine */}
      <div className="mt-8 ml-[3px] h-24 w-px bg-gradient-to-b from-hairlit to-transparent" />

      <div className="mt-4 flex flex-col items-start gap-3">
        <span className="label text-[0.6rem] text-dust">Scroll</span>
        <ChevronDown className="h-2.5 w-5 text-dust [animation:scroll-cue_2.4s_ease-in-out_infinite]" />
      </div>
    </div>
  );
}
