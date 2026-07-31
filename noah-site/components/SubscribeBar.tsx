"use client";

import { useState } from "react";
import { site } from "@/lib/site";
import { SlashedO, Sparkle } from "./Icons";

/**
 * Footer subscribe bar.
 *
 * NOTE: this is client-side only — it validates the address and shows a
 * confirmation, but posts nowhere. Wire `onSubmit` to your list provider
 * (Mailchimp / ConvertKit / a route handler) before launch.
 */
export default function SubscribeBar() {
  const [email, setEmail] = useState("");
  const [done, setDone] = useState(false);

  return (
    <footer
      id="contact"
      className="grid scroll-mt-24 grid-cols-1 items-center gap-10 border-t border-hair bg-void px-8 py-10 lg:grid-cols-3 lg:gap-6 lg:px-10 lg:py-8"
    >
      {/* Left — mark + pitch */}
      <div className="flex items-center gap-6">
        <SlashedO className="h-9 w-9 shrink-0 text-ink" />
        <div className="flex flex-col gap-2">
          <p className="label text-ink">{site.subscribe.title}</p>
          <p className="text-[0.78rem] text-mist">{site.subscribe.blurb}</p>
        </div>
      </div>

      {/* Centre — form */}
      <form
        className="flex w-full items-stretch justify-self-center border border-hair lg:max-w-[32rem]"
        onSubmit={(e) => {
          e.preventDefault();
          setDone(true);
        }}
      >
        <label className="sr-only" htmlFor="subscribe-email">
          {site.subscribe.placeholder}
        </label>
        <input
          id="subscribe-email"
          type="email"
          required
          value={email}
          onChange={(e) => {
            setEmail(e.target.value);
            setDone(false);
          }}
          placeholder={site.subscribe.placeholder}
          className="min-w-0 flex-1 bg-transparent px-5 py-4 text-[0.8rem] text-ink outline-none"
        />
        <button
          type="submit"
          className="ghost-button w-[9.5rem] shrink-0 border-0 border-l border-hair"
          style={{ borderLeftWidth: 1 }}
        >
          {done ? "✓" : site.subscribe.button}
        </button>
      </form>

      {/* Right — sparkle + coordinates */}
      <div className="flex items-center gap-5 lg:justify-self-end">
        <Sparkle className="h-6 w-6 text-white/80 [animation:star-pulse_6s_ease-in-out_infinite]" />
        <p className="label text-[0.62rem] text-mist tabular-nums">
          {site.coordinates}
        </p>
      </div>

      <p
        role="status"
        aria-live="polite"
        className={`label col-span-full text-center text-[0.62rem] text-mist transition-opacity duration-500 ${
          done ? "opacity-100" : "h-0 overflow-hidden opacity-0"
        }`}
      >
        {done ? site.subscribe.success : ""}
      </p>
    </footer>
  );
}
