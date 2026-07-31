/**
 * Eclipse album-art placeholder. Replace by setting `music.cover` in
 * lib/site.ts to an image path — this only renders when that is null.
 */
export default function AlbumArt({ title }: { title: string }) {
  return (
    <svg viewBox="0 0 320 320" className="h-full w-full" role="img" aria-label={`${title} cover art`}>
      <defs>
        <radialGradient id="aa-neb-a" cx="30%" cy="34%" r="52%">
          <stop offset="0%" stopColor="#a97fd0" stopOpacity="0.75" />
          <stop offset="55%" stopColor="#5b4a92" stopOpacity="0.32" />
          <stop offset="100%" stopColor="#000" stopOpacity="0" />
        </radialGradient>
        <radialGradient id="aa-neb-b" cx="76%" cy="66%" r="48%">
          <stop offset="0%" stopColor="#c99ac4" stopOpacity="0.55" />
          <stop offset="60%" stopColor="#4a3a78" stopOpacity="0.22" />
          <stop offset="100%" stopColor="#000" stopOpacity="0" />
        </radialGradient>
        <radialGradient id="aa-corona" cx="50%" cy="50%" r="50%">
          <stop offset="52%" stopColor="#fff" stopOpacity="0" />
          <stop offset="60%" stopColor="#dfe6ff" stopOpacity="0.85" />
          <stop offset="72%" stopColor="#96a8e8" stopOpacity="0.28" />
          <stop offset="100%" stopColor="#000" stopOpacity="0" />
        </radialGradient>
        <radialGradient id="aa-horizon" cx="50%" cy="0%" r="90%">
          <stop offset="0%" stopColor="#8f9ec9" stopOpacity="0.85" />
          <stop offset="18%" stopColor="#2b3050" stopOpacity="0.6" />
          <stop offset="55%" stopColor="#07070d" stopOpacity="1" />
        </radialGradient>
        <clipPath id="aa-clip">
          <rect width="320" height="320" />
        </clipPath>
      </defs>

      <g clipPath="url(#aa-clip)">
        <rect width="320" height="320" fill="#04040a" />
        <rect width="320" height="320" fill="url(#aa-neb-a)" />
        <rect width="320" height="320" fill="url(#aa-neb-b)" />

        {/* star dust */}
        {STARS.map(([x, y, r, o], i) => (
          <circle key={i} cx={x} cy={y} r={r} fill="#e9eeff" opacity={o} />
        ))}

        {/* eclipse */}
        <circle cx="160" cy="128" r="112" fill="url(#aa-corona)" />
        <circle cx="160" cy="128" r="58" fill="#000" />
        <circle cx="160" cy="128" r="58" fill="none" stroke="#eef2ff" strokeWidth="1.2" opacity="0.95" />

        {/* flare points */}
        <path d="M160 44v-26M160 212v26M76 128H50M270 128h-26" stroke="#dbe3ff" strokeWidth="0.8" opacity="0.5" />

        {/* planet horizon at the base */}
        <ellipse cx="160" cy="360" rx="230" ry="130" fill="url(#aa-horizon)" />
        <path
          d="M-70 262 A 230 130 0 0 1 390 262"
          fill="none"
          stroke="#dde5ff"
          strokeWidth="1.3"
          opacity="0.8"
        />

        <text
          x="160"
          y="296"
          textAnchor="middle"
          fill="#ffffff"
          fontSize="14"
          letterSpacing="6"
          fontWeight="200"
          fontFamily="var(--font-display)"
        >
          NØAH
        </text>
      </g>
    </svg>
  );
}

/** Fixed star positions — deterministic so server and client markup match. */
const STARS: [number, number, number, number][] = [
  [24, 38, 1.1, 0.8], [58, 22, 0.7, 0.5], [92, 62, 0.9, 0.65], [140, 28, 0.6, 0.45],
  [206, 46, 1.2, 0.85], [252, 30, 0.7, 0.5], [290, 70, 1, 0.6], [36, 108, 0.8, 0.55],
  [18, 168, 1.1, 0.7], [66, 196, 0.6, 0.4], [280, 140, 0.9, 0.6], [300, 196, 1.2, 0.75],
  [246, 214, 0.7, 0.45], [112, 232, 0.8, 0.5], [196, 250, 0.6, 0.4], [44, 246, 1, 0.55],
  [130, 84, 0.5, 0.35], [222, 108, 0.6, 0.4], [82, 148, 0.5, 0.3], [268, 176, 0.6, 0.38],
];
