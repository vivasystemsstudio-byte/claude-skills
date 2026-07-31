import type { Metadata, Viewport } from "next";
import { Inter, Jost } from "next/font/google";
import "./globals.css";

/**
 * Jost carries the wordmark — a geometric grotesque whose extralight weight
 * matches the hairline lettering in the concept. Inter handles UI text.
 * Swap either here; everything downstream reads the CSS variable.
 */
const jost = Jost({
  subsets: ["latin"],
  weight: ["200", "300", "400"],
  variable: "--font-jost",
  display: "swap",
});

const inter = Inter({
  subsets: ["latin"],
  weight: ["300", "400", "500"],
  variable: "--font-inter",
  display: "swap",
});

export const metadata: Metadata = {
  title: "NØAH — Enter the Frequency",
  description: "Somewhere between stardust and sound. Music, merch and live shows from NØAH.",
  openGraph: {
    title: "NØAH — Enter the Frequency",
    description: "Somewhere between stardust and sound.",
    type: "website",
  },
};

export const viewport: Viewport = {
  themeColor: "#000000",
  colorScheme: "dark",
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en" className={`${jost.variable} ${inter.variable}`}>
      <body>{children}</body>
    </html>
  );
}
