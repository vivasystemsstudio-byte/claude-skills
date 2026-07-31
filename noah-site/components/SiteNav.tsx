"use client";

import { useEffect, useState } from "react";
import { site } from "@/lib/site";
import { Bag, Close, Menu, PlatformIcon } from "./Icons";

export default function SiteNav() {
  const [active, setActive] = useState<string>(site.nav[0].href);
  const [open, setOpen] = useState(false);
  const [scrolled, setScrolled] = useState(false);

  // Highlight the nav item whose section is currently in view.
  useEffect(() => {
    const targets = site.nav
      .map((item) => document.querySelector(item.href))
      .filter((el): el is Element => Boolean(el));

    if (targets.length === 0) return;

    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio)[0];
        if (visible?.target.id) setActive(`#${visible.target.id}`);
      },
      { rootMargin: "-45% 0px -45% 0px", threshold: [0, 0.25, 0.5, 1] },
    );

    targets.forEach((t) => observer.observe(t));
    return () => observer.disconnect();
  }, []);

  useEffect(() => {
    const onScroll = () => setScrolled(window.scrollY > 24);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, []);

  // Lock the page while the mobile menu is open.
  useEffect(() => {
    document.body.style.overflow = open ? "hidden" : "";
    return () => {
      document.body.style.overflow = "";
    };
  }, [open]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && setOpen(false);
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  return (
    <>
      <header
        className={`fixed inset-x-0 top-0 z-50 transition-colors duration-700 ${
          scrolled ? "bg-void/75 backdrop-blur-md" : "bg-transparent"
        }`}
      >
        <nav className="flex items-center justify-between px-6 py-6 lg:px-10">
          {/* Wordmark */}
          <a
            href="#home"
            className="font-display text-2xl font-extralight tracking-wordmark text-ink lg:text-[1.7rem]"
            style={{ letterSpacing: "0.16em" }}
          >
            {site.brand.name}
          </a>

          {/* Centre nav */}
          <ul className="absolute left-1/2 hidden -translate-x-1/2 items-center gap-9 lg:flex xl:gap-12">
            {site.nav.map((item) => {
              const isActive = active === item.href;
              return (
                <li key={item.href}>
                  <a
                    href={item.href}
                    className={`label relative block py-1 transition-colors duration-500 ${
                      isActive ? "text-ink" : "text-mist hover:text-ink"
                    }`}
                    style={{ letterSpacing: "var(--tracking-nav)" }}
                  >
                    {item.label}
                    <span
                      className={`absolute -bottom-1.5 left-0 h-px bg-ink transition-all duration-500 ${
                        isActive ? "w-full opacity-100" : "w-0 opacity-0"
                      }`}
                    />
                  </a>
                </li>
              );
            })}
          </ul>

          {/* Socials + cart */}
          <div className="flex items-center gap-5">
            <div className="hidden items-center gap-5 md:flex">
              {site.socials.map((s) => (
                <a
                  key={s.label}
                  href={s.href}
                  aria-label={s.label}
                  className="text-mist transition-colors duration-400 hover:text-ink"
                >
                  <PlatformIcon name={s.icon} className="h-[19px] w-[19px]" />
                </a>
              ))}
            </div>

            <a
              href={site.cart.href}
              aria-label={`Cart, ${site.cart.count} items`}
              className="relative ml-1 hidden h-9 w-9 place-items-center border border-hair text-mist transition-colors duration-400 hover:border-hairlit hover:text-ink md:grid"
            >
              <Bag className="h-[17px] w-[17px]" />
              <span className="absolute -bottom-1 -right-1 grid h-4 w-4 place-items-center bg-void text-[9px] leading-none text-mist">
                {site.cart.count}
              </span>
            </a>

            <button
              type="button"
              onClick={() => setOpen(true)}
              aria-label="Open menu"
              className="text-mist transition-colors hover:text-ink lg:hidden"
            >
              <Menu className="h-6 w-6" />
            </button>
          </div>
        </nav>
      </header>

      {/* Mobile menu */}
      <div
        className={`fixed inset-0 z-[60] bg-void/97 backdrop-blur-xl transition-opacity duration-500 lg:hidden ${
          open ? "pointer-events-auto opacity-100" : "pointer-events-none opacity-0"
        }`}
      >
        <div className="flex items-center justify-between px-6 py-6">
          <span className="font-display text-2xl font-extralight" style={{ letterSpacing: "0.16em" }}>
            {site.brand.name}
          </span>
          <button type="button" onClick={() => setOpen(false)} aria-label="Close menu" className="text-mist">
            <Close className="h-6 w-6" />
          </button>
        </div>

        <ul className="mt-10 flex flex-col items-center gap-8">
          {site.nav.map((item) => (
            <li key={item.href}>
              <a
                href={item.href}
                onClick={() => setOpen(false)}
                className="label text-lg text-ink"
                style={{ fontSize: "1rem" }}
              >
                {item.label}
              </a>
            </li>
          ))}
        </ul>

        <div className="mt-14 flex items-center justify-center gap-7">
          {site.socials.map((s) => (
            <a key={s.label} href={s.href} aria-label={s.label} className="text-mist">
              <PlatformIcon name={s.icon} className="h-5 w-5" />
            </a>
          ))}
        </div>
      </div>
    </>
  );
}
