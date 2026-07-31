import type { SVGProps } from "react";
import type { IconName } from "@/lib/site";

type Icon = (props: SVGProps<SVGSVGElement>) => React.ReactElement;

const stroke = {
  fill: "none",
  stroke: "currentColor",
  strokeWidth: 1.3,
  strokeLinecap: "round" as const,
  strokeLinejoin: "round" as const,
};

/** The Ø mark, drawn rather than typed so it stays crisp at any size. */
export function SlashedO({ className = "", ...props }: SVGProps<SVGSVGElement>) {
  return (
    <svg viewBox="0 0 40 40" className={className} aria-hidden="true" {...props}>
      <circle cx="20" cy="20" r="13.5" {...stroke} strokeWidth={1.1} />
      <line x1="9" y1="31" x2="31" y2="9" {...stroke} strokeWidth={1.1} />
    </svg>
  );
}

export const Spotify: Icon = (props) => (
  <svg viewBox="0 0 24 24" aria-hidden="true" {...props}>
    <circle cx="12" cy="12" r="9.6" {...stroke} />
    <path d="M7.1 9.3c3.2-1 6.9-.6 9.7 1.1" {...stroke} />
    <path d="M7.8 12.4c2.6-.8 5.6-.5 7.9.9" {...stroke} />
    <path d="M8.5 15.4c2-.6 4.3-.4 6.1.7" {...stroke} />
  </svg>
);

export const SoundCloud: Icon = (props) => (
  <svg viewBox="0 0 24 24" aria-hidden="true" {...props}>
    <path d="M2.6 15.4v-3.1M5.2 15.4v-4.9M7.8 15.4V8.2M10.4 15.4V9.6" {...stroke} />
    <path
      d="M13 15.4V9.9a4.1 4.1 0 0 1 7.7-1.8 3.1 3.1 0 0 1-.6 6.1H13Z"
      {...stroke}
    />
  </svg>
);

export const Instagram: Icon = (props) => (
  <svg viewBox="0 0 24 24" aria-hidden="true" {...props}>
    <rect x="3.2" y="3.2" width="17.6" height="17.6" rx="5.2" {...stroke} />
    <circle cx="12" cy="12" r="4.1" {...stroke} />
    <circle cx="17.1" cy="6.9" r="1.05" fill="currentColor" />
  </svg>
);

export const TikTok: Icon = (props) => (
  <svg viewBox="0 0 24 24" aria-hidden="true" {...props}>
    <path d="M14.2 3.2v10.6a3.9 3.9 0 1 1-3.9-3.9" {...stroke} />
    <path d="M14.2 3.2c.5 2.8 2.2 4.4 5 4.7" {...stroke} />
  </svg>
);

export const Apple: Icon = (props) => (
  <svg viewBox="0 0 24 24" aria-hidden="true" {...props}>
    <path
      d="M16.1 12.6c0-2.2 1.8-3.2 1.9-3.3-1-1.5-2.6-1.7-3.2-1.8-1.4-.1-2.7.8-3.3.8-.7 0-1.7-.8-2.8-.8-1.5 0-2.8.8-3.6 2.2-1.5 2.6-.4 6.5 1.1 8.6.7 1 1.6 2.2 2.7 2.1 1.1 0 1.5-.7 2.8-.7s1.7.7 2.8.7 1.9-1 2.6-2c.8-1.1 1.1-2.2 1.2-2.3-.1 0-2.2-.9-2.2-3.5Z"
      fill="currentColor"
    />
    <path
      d="M14.1 6c.6-.7 1-1.7.9-2.7-.9.04-1.9.6-2.5 1.3-.6.7-1 1.7-.9 2.6 1 .08 2-.5 2.5-1.2Z"
      fill="currentColor"
    />
  </svg>
);

export const Bag: Icon = (props) => (
  <svg viewBox="0 0 24 24" aria-hidden="true" {...props}>
    <path d="M4.4 7.2h15.2l-1.2 12.6a1.3 1.3 0 0 1-1.3 1.2H6.9a1.3 1.3 0 0 1-1.3-1.2L4.4 7.2Z" {...stroke} />
    <path d="M8.9 9V6.3a3.1 3.1 0 0 1 6.2 0V9" {...stroke} />
  </svg>
);

export const Play: Icon = (props) => (
  <svg viewBox="0 0 24 24" aria-hidden="true" {...props}>
    <circle cx="12" cy="12" r="10.6" {...stroke} strokeWidth={1} />
    <path d="M10 8.4 16 12l-6 3.6V8.4Z" fill="currentColor" />
  </svg>
);

export const ArrowRight: Icon = (props) => (
  <svg viewBox="0 0 44 12" aria-hidden="true" {...props}>
    <path d="M0 6h41M36 1.5 41.5 6 36 10.5" {...stroke} strokeWidth={1} />
  </svg>
);

export const ChevronDown: Icon = (props) => (
  <svg viewBox="0 0 24 14" aria-hidden="true" {...props}>
    <path d="M2 2l10 10L22 2" {...stroke} strokeWidth={1} />
  </svg>
);

/** Four-point star used as a sparkle accent. */
export const Sparkle: Icon = (props) => (
  <svg viewBox="0 0 24 24" aria-hidden="true" {...props}>
    <path
      d="M12 0c.5 6.6 4.9 11 11.4 11.6v.8C16.9 13 12.5 17.4 12 24c-.5-6.6-4.9-11-11.4-11.6v-.8C7.1 11 11.5 6.6 12 0Z"
      fill="currentColor"
    />
  </svg>
);

export const Menu: Icon = (props) => (
  <svg viewBox="0 0 24 24" aria-hidden="true" {...props}>
    <path d="M3 7.5h18M3 16.5h18" {...stroke} />
  </svg>
);

export const Close: Icon = (props) => (
  <svg viewBox="0 0 24 24" aria-hidden="true" {...props}>
    <path d="M5 5l14 14M19 5L5 19" {...stroke} />
  </svg>
);

const registry: Record<IconName, Icon> = {
  spotify: Spotify,
  soundcloud: SoundCloud,
  instagram: Instagram,
  tiktok: TikTok,
  apple: Apple,
};

/** Renders a platform icon by the string name used in lib/site.ts. */
export function PlatformIcon({
  name,
  ...props
}: { name: IconName } & SVGProps<SVGSVGElement>) {
  const Component = registry[name];
  return <Component {...props} />;
}
