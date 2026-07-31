import Image from "next/image";
import { site } from "@/lib/site";
import AlbumArt from "./art/AlbumArt";
import Garment from "./art/Garment";
import StageShot from "./art/StageShot";
import { ArrowRight, PlatformIcon, Play } from "./Icons";

function SectionLabel({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex flex-col gap-3">
      <h2 className="label text-ink">{children}</h2>
      <span className="h-px w-11 bg-hairlit" />
    </div>
  );
}

function ArrowLink({ label, href }: { label: string; href: string }) {
  return (
    <a href={href} className="arrow-link label mt-auto pt-10">
      <span>{label}</span>
      <ArrowRight className="h-3 w-11" />
    </a>
  );
}

/** Shell that gives all three panels identical padding and hairline dividers. */
function Panel({
  id,
  label,
  link,
  children,
  className = "",
}: {
  id: string;
  label: string;
  link: { label: string; href: string };
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <section
      id={id}
      className={`flex scroll-mt-24 flex-col border-b border-hair px-8 py-12 lg:border-b-0 lg:border-r lg:px-10 lg:py-14 lg:last:border-r-0 ${className}`}
    >
      <SectionLabel>{label}</SectionLabel>
      <div className="mt-10 flex flex-1 flex-col">{children}</div>
      <ArrowLink label={link.label} href={link.href} />
    </section>
  );
}

export default function PanelRow() {
  const { music, merch, show } = site;

  return (
    <div className="grid grid-cols-1 bg-deep lg:grid-cols-3">
      {/* ---------------------------------------------------------------- MUSIC */}
      <Panel id="music" label={music.sectionLabel} link={music.link}>
        {/* Row when the panel is full-width (below lg) and again at xl. In
            between, the 3-col grid leaves each panel too narrow for a row. */}
        <div className="flex flex-col gap-8 sm:flex-row sm:items-start sm:gap-7 lg:flex-col lg:gap-7 xl:flex-row xl:gap-9">
          <div className="w-full max-w-[10.5rem] shrink-0 border border-hair bg-void xl:max-w-[13rem]">
            <div className="relative aspect-square">
              {music.cover ? (
                <Image
                  src={music.cover}
                  alt={`${music.title} cover art`}
                  fill
                  sizes="(max-width: 1280px) 168px, 208px"
                  className="object-cover"
                />
              ) : (
                <AlbumArt title={music.title} />
              )}
            </div>
          </div>

          <div className="flex min-w-0 flex-col pt-1">
            <p className="label whitespace-nowrap text-dust">{music.kicker}</p>
            <h3
              className="mt-4 font-display text-[1.7rem] font-extralight uppercase leading-none text-ink"
              style={{ letterSpacing: "0.13em" }}
            >
              {music.title}
            </h3>
            <p className="label mt-4 text-mist">{music.subtitle}</p>

            <a
              href={music.listenHref}
              className="group mt-9 inline-flex items-center gap-4 text-mist transition-colors duration-400 hover:text-ink"
            >
              <Play className="h-9 w-9 shrink-0 transition-transform duration-500 group-hover:scale-105" />
              <span className="label whitespace-nowrap">{music.listenLabel}</span>
            </a>

            <div className="mt-9 flex items-center gap-5">
              {music.platforms.map((p) => (
                <a
                  key={p}
                  href="#"
                  aria-label={p}
                  className="text-dust transition-colors duration-400 hover:text-ink"
                >
                  <PlatformIcon name={p} className="h-[18px] w-[18px]" />
                </a>
              ))}
            </div>
          </div>
        </div>
      </Panel>

      {/* ---------------------------------------------------------------- MERCH */}
      <Panel id="merch" label={merch.sectionLabel} link={merch.link}>
        <ul className="flex flex-1 items-center justify-center gap-1 sm:gap-2">
          {merch.products.map((product, i) => (
            <li
              key={product.name}
              /* The hoodie leads, as in the concept; the hat is smallest. */
              className={`group relative flex-1 ${
                i === 0 ? "max-w-[12.5rem]" : i === 1 ? "max-w-[11.5rem]" : "max-w-[10.5rem]"
              }`}
            >
              <a href={merch.link.href} aria-label={product.name} className="block">
                <div className="relative aspect-[200/240] transition-transform duration-700 group-hover:-translate-y-2">
                  {product.src ? (
                    <Image
                      src={product.src}
                      alt={product.name}
                      fill
                      sizes="(max-width: 1024px) 33vw, 12rem"
                      className="object-contain"
                    />
                  ) : (
                    <Garment shape={product.shape} name={product.name} />
                  )}
                </div>
                <span className="sr-only">{product.name}</span>
              </a>
            </li>
          ))}
        </ul>
      </Panel>

      {/* ---------------------------------------------------------------- SHOWS */}
      <Panel id="shows" label={show.sectionLabel} link={show.link}>
        <div className="relative aspect-video w-full overflow-hidden border border-hair bg-void">
          {show.image ? (
            <Image
              src={show.image}
              alt={`${show.venue}, ${show.city}`}
              fill
              sizes="(max-width: 1024px) 100vw, 33vw"
              className="object-cover"
            />
          ) : (
            <StageShot label={`${show.venue}, ${show.city}`} />
          )}
        </div>

        <div className="mt-7 flex items-stretch border border-hair">
          <div className="flex w-[4.75rem] shrink-0 flex-col items-center justify-center gap-1 py-4 xl:w-[5.5rem]">
            <span className="label text-dust">{show.month}</span>
            <span
              className="font-display text-[1.9rem] font-extralight leading-none text-ink"
              style={{ letterSpacing: "0.04em" }}
            >
              {show.day}
            </span>
          </div>

          <div className="flex flex-1 flex-col items-center justify-center gap-2 border-x border-hair px-3 py-4 text-center">
            <p className="label text-ink">{show.venue}</p>
            <p className="label text-[0.62rem] text-mist">{show.city}</p>
          </div>

          <a
            href={show.ticketsHref}
            className="ghost-button w-[6.25rem] shrink-0 border-0 xl:w-[7.5rem]"
          >
            {show.ticketsLabel}
          </a>
        </div>
      </Panel>
    </div>
  );
}
