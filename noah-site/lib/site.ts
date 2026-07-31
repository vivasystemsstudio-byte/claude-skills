/**
 * Every string, link and image slot on the page lives here.
 *
 * Swapping placeholder art for real art: set the `image` / `cover` / `src`
 * fields below to a path under /public (e.g. "/art/gravity.jpg"). When a slot
 * is null the site draws its CSS/SVG placeholder instead, so the layout never
 * collapses while you are still sourcing assets.
 */

export type IconName =
  | "spotify"
  | "soundcloud"
  | "instagram"
  | "tiktok"
  | "apple";

export const site = {
  brand: {
    name: "NØAH",
    /** Standalone mark, drawn as SVG (see components/Icons.tsx -> SlashedO). */
    eyebrow: "Enter the Frequency",
    tagline: "Somewhere between stardust and sound.",
    cta: "Enter the Frequency",
    ctaHref: "#music",
  },

  /**
   * All six items from the concept. Home / Music / Merch / Shows / Contact
   * resolve to real sections on this page. "About" has no section yet — it is
   * a placeholder for a future /about page, so it currently does nothing.
   */
  nav: [
    { label: "Home", href: "#home" },
    { label: "Music", href: "#music" },
    { label: "Merch", href: "#merch" },
    { label: "Shows", href: "#shows" },
    { label: "About", href: "#about" },
    { label: "Contact", href: "#contact" },
  ],

  socials: [
    { label: "Spotify", href: "#", icon: "spotify" as IconName },
    { label: "SoundCloud", href: "#", icon: "soundcloud" as IconName },
    { label: "Instagram", href: "#", icon: "instagram" as IconName },
    { label: "TikTok", href: "#", icon: "tiktok" as IconName },
  ],

  cart: { count: 0, href: "#merch" },

  /** Left-hand scroll rail in the hero. */
  rail: [
    { index: "01", href: "#home", label: "Home" },
    { index: "02", href: "#music", label: "Music" },
    { index: "03", href: "#merch", label: "Merch" },
    { index: "04", href: "#shows", label: "Shows" },
  ],

  music: {
    sectionLabel: "Music",
    kicker: "Latest Release",
    title: "Gravity",
    subtitle: "Original Mix",
    listenLabel: "Listen Now",
    listenHref: "#",
    /** Album art. null -> generated eclipse placeholder. */
    cover: null as string | null,
    platforms: ["spotify", "soundcloud", "apple"] as IconName[],
    link: { label: "View All Music", href: "#" },
  },

  merch: {
    sectionLabel: "Merch",
    /** Product shots. Each src null -> generated garment silhouette. */
    products: [
      { name: "Constellation Hoodie", shape: "hoodie" as const, src: null as string | null },
      { name: "Eclipse Tee", shape: "tee" as const, src: null as string | null },
      { name: "Frequency Bucket Hat", shape: "bucket" as const, src: null as string | null },
    ],
    link: { label: "View Collection", href: "#" },
  },

  show: {
    sectionLabel: "Next Show",
    month: "Jun",
    day: "21",
    venue: "Club Aurora",
    city: "Dallas, TX",
    ticketsLabel: "Tickets",
    ticketsHref: "#",
    /** Show photo. null -> generated stage placeholder. */
    image: null as string | null,
    link: { label: "View All Shows", href: "#" },
  },

  subscribe: {
    title: "Join the Frequency",
    blurb: "Exclusive updates. New music. Special events.",
    placeholder: "Email address",
    button: "Subscribe",
    /** Shown after a successful (client-side only) submit. */
    success: "You're on the frequency.",
  },

  /** Bottom-right coordinates. Dallas, TX in the concept. */
  coordinates: "33.7490° N, 84.3880° W",
} as const;
