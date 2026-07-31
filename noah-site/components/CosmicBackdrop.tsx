import Starfield from "./Starfield";
import { Sparkle } from "./Icons";

/**
 * The hero sky, built entirely from CSS gradients — no image assets, so it
 * scales to any viewport and re-tints from the tokens in globals.css.
 *
 * Layers, back to front:
 *   1. base vignette
 *   2. nebula clouds (screen-blended, slowly drifting)
 *   3. canvas starfield
 *   4. upper limb — a very large circle whose top rim reads as a thin arc
 *   5. apex flare sitting on that rim
 *   6. lower planet — a smaller circle forming the horizon at the bottom
 *
 * To drop in a real render instead, put it behind everything and dial the
 * limb opacities down (see README).
 */
export default function CosmicBackdrop() {
  return (
    <div className="pointer-events-none absolute inset-0 overflow-hidden">
      {/* 1 — base */}
      <div
        className="absolute inset-0"
        style={{
          background:
            "radial-gradient(120% 80% at 50% 42%, #0b0b16 0%, #05050b 45%, #000 100%)",
        }}
      />

      {/* 2 — nebula clouds: two tight patches flanking the wordmark, as in the
             concept, rather than one broad wash across the middle. */}
      <div
        className="absolute left-[7%] top-[9%] h-[38%] w-[26%] [animation:nebula-drift_26s_ease-in-out_infinite]"
        style={{
          background:
            "radial-gradient(48% 52% at 46% 40%, rgba(186,132,214,0.62) 0%, rgba(122,84,178,0.3) 38%, transparent 70%)",
          filter: "blur(30px)",
          mixBlendMode: "screen",
        }}
      />
      <div
        className="absolute left-[3%] top-[22%] h-[26%] w-[17%] opacity-70 [animation:nebula-drift_38s_ease-in-out_infinite_reverse]"
        style={{
          background:
            "radial-gradient(50% 50% at 50% 50%, rgba(150,116,206,0.45) 0%, transparent 68%)",
          filter: "blur(34px)",
          mixBlendMode: "screen",
        }}
      />
      <div
        className="absolute right-[6%] top-[8%] h-[36%] w-[25%] [animation:nebula-drift_32s_ease-in-out_infinite_reverse]"
        style={{
          background:
            "radial-gradient(48% 52% at 54% 42%, rgba(214,158,208,0.55) 0%, rgba(132,92,182,0.28) 40%, transparent 72%)",
          filter: "blur(32px)",
          mixBlendMode: "screen",
        }}
      />
      <div
        className="absolute right-[2%] top-[24%] h-[24%] w-[16%] opacity-65 [animation:nebula-drift_44s_ease-in-out_infinite]"
        style={{
          background:
            "radial-gradient(50% 50% at 50% 50%, rgba(178,124,196,0.4) 0%, transparent 66%)",
          filter: "blur(36px)",
          mixBlendMode: "screen",
        }}
      />

      {/* 3 — stars */}
      <Starfield />

      {/* 4 — upper limb: huge circle, only its top rim is on screen */}
      <div
        className="absolute left-1/2 top-[12%] aspect-square w-[236vw] -translate-x-1/2 rounded-full"
        style={{
          boxShadow: [
            "inset 0 1.4px 0 rgba(255,255,255,0.85)",
            "inset 0 6px 18px -6px rgba(190,205,255,0.45)",
            "0 -2px 50px -8px rgba(150,175,255,0.28)",
          ].join(", "),
        }}
      />

      {/* 5 — apex flare on the upper rim. Kept small so it sits clear of the
             nav row, as in the concept. */}
      <div className="absolute left-1/2 top-[12%] -translate-x-1/2 -translate-y-1/2">
        <div
          className="h-28 w-28 rounded-full sm:h-40 sm:w-40"
          style={{
            background:
              "radial-gradient(50% 50% at 50% 50%, rgba(255,255,255,0.95) 0%, rgba(205,215,255,0.4) 15%, rgba(150,170,255,0.12) 36%, transparent 68%)",
          }}
        />
        <Sparkle className="absolute inset-0 m-auto h-11 w-11 text-white/90 [animation:star-pulse_5s_ease-in-out_infinite] sm:h-16 sm:w-16" />
        {/* horizontal lens streak */}
        <div
          className="absolute left-1/2 top-1/2 h-px w-[38vw] max-w-[600px] -translate-x-1/2 -translate-y-1/2"
          style={{
            background:
              "linear-gradient(90deg, transparent, rgba(200,215,255,0.45) 34%, rgba(255,255,255,0.8) 50%, rgba(200,215,255,0.45) 66%, transparent)",
          }}
        />
      </div>

      {/* 6 — lower planet: the horizon */}
      <div
        className="absolute left-1/2 top-[64%] aspect-square w-[190vw] -translate-x-1/2 rounded-full"
        style={{
          background:
            "radial-gradient(100% 55% at 50% 0%, rgba(118,132,178,0.5) 0%, rgba(46,50,78,0.34) 6%, rgba(14,14,24,0.97) 22%, #000 48%)",
          boxShadow: [
            "inset 0 1.8px 0 rgba(255,255,255,0.92)",
            "inset 0 5px 14px -4px rgba(196,214,255,0.6)",
            "0 -6px 90px -24px rgba(140,165,235,0.34)",
          ].join(", "),
        }}
      />

      {/* horizon glow, centred on the planet's crown */}
      <div
        className="absolute left-1/2 top-[64%] h-[22vh] w-[110vw] -translate-x-1/2 -translate-y-1/2"
        style={{
          background:
            "radial-gradient(50% 50% at 50% 50%, rgba(214,226,255,0.34) 0%, rgba(140,160,230,0.12) 32%, transparent 70%)",
          filter: "blur(10px)",
        }}
      />

      {/* bottom fade into the panels below */}
      <div className="absolute inset-x-0 bottom-0 h-32 bg-gradient-to-b from-transparent to-void" />
    </div>
  );
}
