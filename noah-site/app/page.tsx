import Hero from "@/components/Hero";
import PanelRow from "@/components/PanelRow";
import ScrollRail from "@/components/ScrollRail";
import SiteNav from "@/components/SiteNav";
import SubscribeBar from "@/components/SubscribeBar";

export default function Home() {
  return (
    <>
      <SiteNav />
      <ScrollRail />
      <main>
        <Hero />
        <PanelRow />
      </main>
      <SubscribeBar />
    </>
  );
}
