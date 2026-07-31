# NØAH — artist site

Implementation of the website concept: a dark, cosmic homepage for the artist
NØAH. Hero with a full-bleed starfield and planetary horizon, a three-panel
Music / Merch / Next Show row, and a subscribe footer.

Built with **Next.js 16 (App Router) + React 19 + Tailwind CSS v4**, TypeScript
throughout.

## Running it

```bash
npm install
npm run dev      # http://localhost:3000
npm run build    # production build
npm start        # serve the production build
```

## Where to change things

Two files cover almost everything.

| I want to change… | Edit |
|---|---|
| Any text, link, date, product name, coordinates | `lib/site.ts` |
| Colours, fonts, letter-spacing, button/link styles | `app/globals.css` (the `@theme` block at the top) |

`@theme` tokens become Tailwind utilities automatically — `--color-mist`
gives you `text-mist`, `bg-mist`, `border-mist`, and so on. Change the token,
and every use of it moves.

The two typefaces are set in `app/layout.tsx` via `next/font`: **Jost**
(extralight) carries the NØAH wordmark, **Inter** handles UI text. Swap either
one there; the rest of the site reads the CSS variable.

## Dropping in real artwork

Every image slot renders a generated SVG placeholder when its source is
`null`, so the layout never collapses while assets are still being made. Put
files in `public/` and point the slot at them in `lib/site.ts`:

```ts
music: { cover: "/art/gravity.jpg", … }
merch: { products: [{ …, src: "/merch/hoodie.png" }, …] }
show:  { image: "/shows/club-aurora.jpg", … }
```

The placeholders they replace live in `components/art/` — `AlbumArt.tsx`
(eclipse cover), `Garment.tsx` (hoodie / tee / bucket hat silhouettes),
`StageShot.tsx` (stage arch + crowd).

### Replacing the hero sky with a render

The hero backdrop in `components/CosmicBackdrop.tsx` is pure CSS — gradients
for the nebulae, two very large circles for the upper limb and the planet
horizon, and a canvas starfield. Numbered comments mark each layer. To use a
real render instead, add it as the bottom layer and reduce the opacity of
layers 4–6 rather than deleting them; the rim highlights are what tie the
composition to the foreground text.

## Structure

```
app/
  layout.tsx        fonts, metadata, <html>/<body>
  page.tsx          section order
  globals.css       design tokens, base styles, keyframes
  icon.svg          favicon (the Ø mark)
components/
  SiteNav.tsx       fixed nav, scroll-spy active state, mobile menu
  ScrollRail.tsx    left 01–04 rail, fades past the hero
  Hero.tsx          wordmark, tagline, CTA
  CosmicBackdrop.tsx  nebulae, starfield, planetary limbs
  Starfield.tsx     canvas star layer with pointer parallax
  OrbitDiagram.tsx  right-hand orbital rings
  PanelRow.tsx      Music / Merch / Next Show
  SubscribeBar.tsx  footer + email capture
  Icons.tsx         all SVG icons and the Ø mark
  art/              swappable image placeholders
lib/site.ts         all copy, links and image slots
```

## Notes and known gaps

- **The subscribe form posts nowhere.** It validates the address and shows a
  confirmation client-side only. Wire the `onSubmit` in
  `components/SubscribeBar.tsx` to your list provider before launch.
- **Nav is homepage-only.** Home / Music / Merch / Shows / Contact scroll to
  real sections. **About has no section yet** — it is a placeholder for a
  future page and currently does nothing. Social, cart, ticket and "view
  all" links are all `#` placeholders.
- **Motion** honours `prefers-reduced-motion`: the starfield paints once, and
  all CSS animation and smooth scrolling are disabled.
- **Verified** at 390 / 768 / 1024 / 1280 / 1536 / 1920px — no horizontal
  overflow, nav scroll-spy, mobile menu (including Escape to close), and the
  subscribe confirmation all behave.
