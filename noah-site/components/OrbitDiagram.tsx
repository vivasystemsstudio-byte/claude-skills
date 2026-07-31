import { SlashedO } from "./Icons";

type Ring = {
  rx: number;
  ry: number;
  rotate: number;
  dash?: string;
  opacity: number;
  /** Angle (deg) of the body riding this orbit. null = no body. */
  bodyAt: number | null;
  bodyR: number;
  duration: number;
  reverse?: boolean;
};

const rings: Ring[] = [
  { rx: 60, ry: 26, rotate: -18, opacity: 0.85, bodyAt: 200, bodyR: 1.6, duration: 34 },
  { rx: 104, ry: 46, rotate: -14, opacity: 0.7, bodyAt: 25, bodyR: 2.1, duration: 52, reverse: true },
  { rx: 152, ry: 68, rotate: -22, dash: "1 7", opacity: 0.85, bodyAt: 160, bodyR: 1.7, duration: 74 },
  { rx: 202, ry: 92, rotate: -12, opacity: 0.5, bodyAt: 300, bodyR: 2.4, duration: 96, reverse: true },
  { rx: 252, ry: 116, rotate: -20, dash: "1 9", opacity: 0.6, bodyAt: 70, bodyR: 1.5, duration: 120 },
];

/** Position of a body on an ellipse, pre-rotation. */
function bodyPos(rx: number, ry: number, deg: number) {
  const rad = (deg * Math.PI) / 180;
  return { x: rx * Math.cos(rad), y: ry * Math.sin(rad) };
}

/**
 * The orbital diagram anchored to the right of the hero. Each ring rotates on
 * its own axis at its own rate; the whole thing is decorative.
 */
export default function OrbitDiagram({ className = "" }: { className?: string }) {
  return (
    <div className={className} aria-hidden="true">
      <div className="relative aspect-square w-full">
        {rings.map((ring, i) => (
          <div
            key={i}
            className="absolute inset-0"
            style={{
              animation: `${ring.reverse ? "orbit-spin-reverse" : "orbit-spin"} ${ring.duration}s linear infinite`,
            }}
          >
            <svg viewBox="-300 -300 600 600" className="h-full w-full overflow-visible">
              <g transform={`rotate(${ring.rotate})`}>
                <ellipse
                  cx="0"
                  cy="0"
                  rx={ring.rx}
                  ry={ring.ry}
                  fill="none"
                  stroke="rgba(214,224,255,0.85)"
                  strokeWidth="0.7"
                  strokeDasharray={ring.dash}
                  opacity={ring.opacity}
                />
                {ring.bodyAt !== null &&
                  (() => {
                    const p = bodyPos(ring.rx, ring.ry, ring.bodyAt);
                    return (
                      <>
                        <circle cx={p.x} cy={p.y} r={ring.bodyR * 4} fill="rgba(190,205,255,0.14)" />
                        <circle cx={p.x} cy={p.y} r={ring.bodyR} fill="rgba(240,245,255,0.95)" />
                      </>
                    );
                  })()}
              </g>
            </svg>
          </div>
        ))}

        {/* Static core */}
        <div className="absolute inset-0 grid place-items-center">
          <div
            className="grid h-[13%] w-[13%] place-items-center rounded-full"
            style={{
              background:
                "radial-gradient(50% 50% at 50% 50%, rgba(190,205,255,0.16) 0%, transparent 70%)",
            }}
          >
            <SlashedO className="h-full w-full text-white/75" />
          </div>
        </div>
      </div>
    </div>
  );
}
