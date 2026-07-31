export type GarmentShape = "hoodie" | "tee" | "bucket";

/**
 * Merch silhouettes. These stand in until real product photography lands —
 * set `src` on the product in lib/site.ts and the photo is used instead.
 *
 * All three share the 200x240 viewBox so their baselines line up in the row.
 */
export default function Garment({
  shape,
  name,
}: {
  shape: GarmentShape;
  name: string;
}) {
  const cloth = {
    fill: "url(#g-body)",
    stroke: "rgba(255,255,255,0.18)",
    strokeWidth: 1.1,
    strokeLinejoin: "round" as const,
  };

  const seam = {
    fill: "none",
    stroke: "rgba(255,255,255,0.13)",
    strokeWidth: 1,
    strokeLinecap: "round" as const,
  };

  return (
    <svg viewBox="0 0 200 240" className="h-full w-full" role="img" aria-label={name}>
      <defs>
        <linearGradient id="g-body" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#1a1a23" />
          <stop offset="50%" stopColor="#0d0d13" />
          <stop offset="100%" stopColor="#050508" />
        </linearGradient>
        <linearGradient id="g-hood" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#14141c" />
          <stop offset="100%" stopColor="#08080d" />
        </linearGradient>
        <radialGradient id="g-print" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stopColor="#ffffff" stopOpacity="0.85" />
          <stop offset="42%" stopColor="#b9c6ff" stopOpacity="0.3" />
          <stop offset="100%" stopColor="#ffffff" stopOpacity="0" />
        </radialGradient>
      </defs>

      {shape === "hoodie" && (
        <g>
          {/* Hood, sitting behind the shoulders. Deliberately wider than it is
              tall — a circular hood reads as a head. */}
          <path
            d="M56 78 C56 46 76 36 100 36 C124 36 144 46 144 78 Z"
            fill="url(#g-hood)"
            stroke="rgba(255,255,255,0.15)"
            strokeWidth="1.1"
          />
          {/* Sleeves as their own shapes — a single outline reads as a tee at
              this size. Drawn before the body so the body overlaps them. */}
          <path d="M56 62 L20 90 C13 95 11 104 14 112 L30 150 L58 136 Z" {...cloth} />
          <path d="M144 62 L180 90 C187 95 189 104 186 112 L170 150 L142 136 Z" {...cloth} />
          {/* cuffs */}
          <path d="M18 128 L46 116M182 128L154 116" {...seam} />
          {/* body */}
          <path
            d="M74 56 C78 72 87 80 100 80 C113 80 122 72 126 56 L146 62 C150 64 152 68 152 73 L152 226 C152 232 147 236 141 236 L59 236 C53 236 48 232 48 226 L48 73 C48 68 50 64 54 62 Z"
            {...cloth}
          />
          {/* neckline */}
          <path d="M74 56 C78 72 87 80 100 80 C113 80 122 72 126 56" {...seam} />
          {/* drawstrings */}
          <path d="M91 78v26M109 78v26" fill="none" stroke="rgba(255,255,255,0.26)" strokeWidth="1" strokeLinecap="round" />
          <circle cx="91" cy="106" r="1.7" fill="rgba(255,255,255,0.3)" />
          <circle cx="109" cy="106" r="1.7" fill="rgba(255,255,255,0.3)" />
          {/* kangaroo pocket — a seam, not a box */}
          <path
            d="M64 180 C88 176 112 176 136 180 L134 208 C134 212 66 212 66 208 Z"
            fill="none"
            stroke="rgba(255,255,255,0.09)"
            strokeWidth="1"
          />
          {/* chest print */}
          <circle cx="100" cy="132" r="30" fill="url(#g-print)" opacity="0.42" />
          <circle cx="84" cy="132" r="8" fill="none" stroke="#fff" strokeWidth="1" opacity="0.85" />
          <line x1="78" y1="138" x2="90" y2="126" stroke="#fff" strokeWidth="1" opacity="0.85" />
          <text
            x="98"
            y="136"
            fill="#fff"
            fontSize="9.5"
            letterSpacing="2.6"
            fontWeight="200"
            opacity="0.9"
            fontFamily="var(--font-display)"
          >
            NØAH
          </text>
        </g>
      )}

      {shape === "tee" && (
        <g>
          <path
            d="M74 26 L40 34 C28 39 21 51 19 63 L11 108 L44 117 L44 214 C44 221 49 226 56 226 L144 226 C151 226 156 221 156 214 L156 117 L189 108 L181 63 C179 51 172 39 160 34 L126 26 C122 42 112 50 100 50 C88 50 78 42 74 26 Z"
            {...cloth}
          />
          {/* collar */}
          <path d="M74 26 C78 42 88 50 100 50 C112 50 122 42 126 26" {...seam} />
          <path d="M78 24 C82 38 90 45 100 45 C110 45 118 38 122 24" {...seam} />
          {/* sleeve seams */}
          <path d="M11 108 L44 117M189 108L156 117" {...seam} />
          <path d="M40 34 C52 44 62 50 74 52M160 34C148 44 138 50 126 52" {...seam} />
          {/* print */}
          <circle cx="100" cy="150" r="42" fill="url(#g-print)" opacity="0.38" />
          <path d="M60 170 A 46 46 0 0 1 140 170" fill="none" stroke="#fff" strokeWidth="1" opacity="0.75" />
          <path
            d="M100 126c.35 4.6 3.4 7.7 8 8v.6c-4.6.35-7.65 3.4-8 8-.35-4.6-3.4-7.65-8-8V134c4.6-.3 7.65-3.4 8-8Z"
            fill="#fff"
            opacity="0.9"
          />
          <text
            x="100"
            y="108"
            textAnchor="middle"
            fill="#fff"
            fontSize="11"
            letterSpacing="3.6"
            fontWeight="200"
            opacity="0.92"
            fontFamily="var(--font-display)"
          >
            NØAH
          </text>
        </g>
      )}

      {shape === "bucket" && (
        <g>
          {/* Crown — short and wide. A tall crown reads as a lampshade. */}
          <path
            d="M56 132 L56 106 C56 82 71 74 100 74 C129 74 144 82 144 106 L144 132 Z"
            {...cloth}
          />
          {/* Brim — wider than the crown and angled down, drawn over it. */}
          <path
            d="M14 132 C14 124 44 118 100 118 C156 118 186 124 186 132 C186 154 148 168 100 168 C52 168 14 154 14 132 Z"
            {...cloth}
          />
          {/* brim topstitch */}
          <path d="M28 133 C28 127 54 122 100 122 C146 122 172 127 172 133" {...seam} />
          {/* crown seam */}
          <path d="M56 116 C56 92 71 84 100 84 C129 84 144 92 144 116" {...seam} />
          <text
            x="100"
            y="106"
            textAnchor="middle"
            fill="#fff"
            fontSize="10.5"
            letterSpacing="3"
            fontWeight="200"
            opacity="0.9"
            fontFamily="var(--font-display)"
          >
            NØAH
          </text>
        </g>
      )}
    </svg>
  );
}
