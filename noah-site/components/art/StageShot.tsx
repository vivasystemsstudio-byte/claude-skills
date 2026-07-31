/**
 * Live-show placeholder: glowing arch, booth silhouette, crowd. Replace by
 * setting `show.image` in lib/site.ts to a photo path.
 *
 * All randomness is baked into fixed arrays so server and client render
 * identical markup.
 */
export default function StageShot({ label }: { label: string }) {
  return (
    <svg viewBox="0 0 640 360" className="h-full w-full" role="img" aria-label={label}>
      <defs>
        <linearGradient id="ss-sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#0a0a16" />
          <stop offset="45%" stopColor="#141026" />
          <stop offset="100%" stopColor="#05050b" />
        </linearGradient>
        <radialGradient id="ss-bloom" cx="50%" cy="46%" r="46%">
          <stop offset="0%" stopColor="#c6b4ff" stopOpacity="0.5" />
          <stop offset="45%" stopColor="#7d6bd6" stopOpacity="0.22" />
          <stop offset="100%" stopColor="#000" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="ss-arch" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0%" stopColor="#8f7ee0" stopOpacity="0.25" />
          <stop offset="50%" stopColor="#ffffff" stopOpacity="0.95" />
          <stop offset="100%" stopColor="#8f7ee0" stopOpacity="0.25" />
        </linearGradient>
        <linearGradient id="ss-beam" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#cbd4ff" stopOpacity="0.35" />
          <stop offset="100%" stopColor="#cbd4ff" stopOpacity="0" />
        </linearGradient>
        <clipPath id="ss-clip">
          <rect width="640" height="360" />
        </clipPath>
      </defs>

      <g clipPath="url(#ss-clip)">
        <rect width="640" height="360" fill="url(#ss-sky)" />
        <rect width="640" height="360" fill="url(#ss-bloom)" />

        {/* star field behind the rig */}
        {STARS.map(([x, y, r, o], i) => (
          <circle key={i} cx={x} cy={y} r={r} fill="#dfe6ff" opacity={o} />
        ))}

        {/* light beams from the rig */}
        {BEAMS.map(([x1, x2, x3], i) => (
          <path key={i} d={`M320 96 L${x1} 300 L${x2} 300 Z`} fill="url(#ss-beam)" opacity={0.5} transform={`translate(${x3} 0)`} />
        ))}

        {/* the arch */}
        <path
          d="M150 300 A 170 170 0 0 1 490 300"
          fill="none"
          stroke="url(#ss-arch)"
          strokeWidth="6"
          opacity="0.9"
        />
        <path
          d="M150 300 A 170 170 0 0 1 490 300"
          fill="none"
          stroke="#ffffff"
          strokeWidth="1.4"
          opacity="0.95"
        />
        <path
          d="M172 300 A 148 148 0 0 1 468 300"
          fill="none"
          stroke="#cdbcff"
          strokeWidth="0.9"
          opacity="0.5"
          strokeDasharray="2 8"
        />

        {/* truss verticals */}
        <path d="M96 130v170M544 130v170" stroke="#b9c4ff" strokeWidth="1" opacity="0.28" />
        {[150, 180, 210, 240, 270].map((y) => (
          <g key={y}>
            <circle cx="96" cy={y} r="2.2" fill="#e6ecff" opacity="0.5" />
            <circle cx="544" cy={y} r="2.2" fill="#e6ecff" opacity="0.5" />
          </g>
        ))}

        {/* booth + DJ silhouette */}
        <rect x="272" y="266" width="96" height="34" fill="#05050a" />
        <rect x="272" y="266" width="96" height="34" fill="none" stroke="rgba(255,255,255,0.16)" strokeWidth="1" />
        <circle cx="320" cy="250" r="11" fill="#05050a" />
        <path d="M300 266 C302 254 310 246 320 246 C330 246 338 254 340 266 Z" fill="#05050a" />

        {/* crowd */}
        <rect y="300" width="640" height="60" fill="#010104" />
        {CROWD.map(([x, h, w], i) => (
          <g key={i} fill="#020206">
            <circle cx={x} cy={300 - h} r={w} />
            <rect x={x - w} y={300 - h} width={w * 2} height={h + 20} rx={w * 0.6} />
          </g>
        ))}
        {HANDS.map(([x, y, r], i) => (
          <path
            key={i}
            d={`M${x} 306 L${x + r} ${y}`}
            stroke="#020206"
            strokeWidth="3"
            strokeLinecap="round"
          />
        ))}

        {/* haze over the crowd */}
        <rect
          y="250"
          width="640"
          height="70"
          fill="url(#ss-bloom)"
          opacity="0.5"
        />
      </g>
    </svg>
  );
}

const STARS: [number, number, number, number][] = [
  [40, 40, 1.1, 0.7], [110, 24, 0.7, 0.45], [188, 58, 0.9, 0.55], [255, 30, 0.6, 0.4],
  [396, 42, 1, 0.6], [470, 22, 0.7, 0.45], [556, 62, 1.1, 0.65], [610, 34, 0.8, 0.5],
  [72, 96, 0.6, 0.35], [520, 108, 0.7, 0.4], [300, 18, 0.9, 0.5], [352, 62, 0.6, 0.35],
  [24, 150, 0.8, 0.35], [614, 142, 0.9, 0.4], [148, 108, 0.5, 0.3], [452, 96, 0.6, 0.32],
];

const BEAMS: [number, number, number][] = [
  [180, 250, -110], [240, 300, -50], [340, 400, 50], [390, 460, 110],
];

/** [x, height, width] */
const CROWD: [number, number, number][] = [
  [18, 26, 9], [52, 34, 10], [88, 22, 8], [124, 30, 9], [158, 38, 11], [196, 24, 8],
  [232, 32, 10], [266, 20, 8], [300, 28, 9], [336, 36, 10], [372, 22, 8], [406, 30, 9],
  [442, 26, 10], [478, 34, 9], [512, 20, 8], [548, 30, 10], [584, 24, 9], [618, 32, 10],
];

/** [x, y, dx] — raised arms */
const HANDS: [number, number, number][] = [
  [40, 258, 6], [106, 250, -5], [176, 246, 7], [248, 256, -6], [318, 244, 5],
  [388, 252, -7], [458, 246, 6], [528, 256, -5], [600, 250, 6],
];
