import { site } from "@/lib/site";
import CosmicBackdrop from "./CosmicBackdrop";
import OrbitDiagram from "./OrbitDiagram";
import { Sparkle } from "./Icons";

export default function Hero() {
  return (
    <section
      id="home"
      className="relative flex min-h-svh items-center justify-center overflow-hidden border-b border-hair"
    >
      <CosmicBackdrop />

      <OrbitDiagram className="pointer-events-none absolute right-[-13%] top-[31%] hidden w-[46vw] max-w-[660px] -translate-y-1/2 opacity-90 lg:block" />

      <div className="relative z-10 flex flex-col items-center px-6 pt-24 text-center">
        <p
          className="label animate-rise text-mist"
          style={{ animationDelay: "0.1s", letterSpacing: "0.42em" }}
        >
          {site.brand.eyebrow}
        </p>

        <h1
          className="animate-rise mt-7 font-display text-[clamp(3.2rem,13vw,9.5rem)] font-extralight leading-[0.95] text-ink"
          style={{ animationDelay: "0.24s", letterSpacing: "var(--tracking-wordmark)" }}
        >
          {site.brand.name}
        </h1>

        <Sparkle
          className="animate-rise mt-6 h-5 w-5 text-white/85 [animation:star-pulse_4s_ease-in-out_infinite]"
        />

        <p
          className="animate-rise mt-6 max-w-xl text-[0.7rem] text-mist sm:text-[0.78rem]"
          style={{
            animationDelay: "0.4s",
            letterSpacing: "0.24em",
            textTransform: "uppercase",
          }}
        >
          {site.brand.tagline}
        </p>

        <a
          href={site.brand.ctaHref}
          className="ghost-button animate-rise mt-12 h-14 w-[min(88vw,22rem)]"
          style={{ animationDelay: "0.56s" }}
        >
          {site.brand.cta}
        </a>
      </div>
    </section>
  );
}
