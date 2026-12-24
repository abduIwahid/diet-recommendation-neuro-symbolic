"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import dynamic from "next/dynamic";
import {
  ArrowDown, CheckCircle2, Database, Leaf, Loader2, RefreshCw,
  ScanSearch, TriangleAlert, WifiOff,
} from "lucide-react";
import { AnimatePresence, motion } from "motion/react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { CheckerTabs, ProfileBuilder } from "@/components/checker";
import { HowItWorks } from "@/components/how-it-works";
import { MenuExplorer } from "@/components/menu-explorer";
import { Reveal } from "@/components/reveal";
import { VerdictPanel } from "@/components/verdict-panel";
import {
  analyseDish, analysePredictions, cachedCatalog, loadCatalog, type Catalog,
} from "@/lib/api";
import type { ProfileSelection, VerdictPackage } from "@/lib/types";
import { cn, pretty } from "@/lib/utils";

const HeroCanvas = dynamic(
  () => import("@/components/hero-canvas").then((m) => m.HeroCanvas),
  { ssr: false },
);

interface Toast { id: number; kind: "ok" | "error"; text: string }

export default function Home() {
  const [catalog, setCatalog] = useState<Catalog>(cachedCatalog);
  const [catalogLoading, setCatalogLoading] = useState(true);
  const [selection, setSelection] = useState<ProfileSelection>({ kind: "demo", demo_user: "sara" });
  const [selectedDish, setSelectedDish] = useState("pad_thai");
  const [verdict, setVerdict] = useState<VerdictPackage | null>(null);
  const [checking, setChecking] = useState(false);
  const [photoBusy, setPhotoBusy] = useState(false);
  const [photoStatus, setPhotoStatus] = useState("");
  const [preview, setPreview] = useState<string | null>(null);
  const [toasts, setToasts] = useState<Toast[]>([]);
  const verdictRef = useRef<HTMLDivElement>(null);

  const toast = useCallback((kind: Toast["kind"], text: string) => {
    const id = Date.now() + Math.random();
    setToasts((t) => [...t.slice(-2), { id, kind, text }]);
    setTimeout(() => setToasts((t) => t.filter((x) => x.id !== id)), 5200);
  }, []);

  const refreshCatalog = useCallback(async () => {
    setCatalogLoading(true);
    const next = await loadCatalog();
    setCatalog(next);
    setCatalogLoading(false);
    return next;
  }, []);

  useEffect(() => { void refreshCatalog(); }, [refreshCatalog]);

  const scrollToVerdict = () => {
    if (window.innerWidth < 1024) {
      verdictRef.current?.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  };

  const runDishCheck = useCallback(async (dish: string, sel: ProfileSelection) => {
    setChecking(true);
    try {
      const pkg = await analyseDish(dish, sel);
      setVerdict(pkg);
      toast("ok", `${pretty(dish)} checked: ${pkg.verdict_label}.`);
      scrollToVerdict();
    } catch (err) {
      toast("error", err instanceof Error ? err.message : "The check failed.");
    } finally {
      setChecking(false);
    }
  }, [toast]);

  const handlePhoto = useCallback(async (source: Blob | string, previewUrl: string) => {
    setPreview(previewUrl);
    setPhotoBusy(true);
    setPhotoStatus("Preparing recognition");
    try {
      const { recogniseDish } = await import("@/lib/onnx");
      const predictions = await recogniseDish(source, setPhotoStatus);
      setPhotoStatus("Asking the rule engine for a verdict");
      const pkg = await analysePredictions(predictions, selection);
      setVerdict(pkg);
      toast(
        pkg.uncertain ? "error" : "ok",
        pkg.uncertain
          ? "Recognition was below the 0.60 threshold, so the engine returned uncertain."
          : `Recognised ${pretty(predictions[0].label)} and derived a verdict.`,
      );
      scrollToVerdict();
    } catch (err) {
      toast("error", err instanceof Error ? err.message : "Photo recognition failed.");
    } finally {
      setPhotoBusy(false);
      setPhotoStatus("");
    }
  }, [selection, toast]);

  const rerunTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const handleSelectionChange = (sel: ProfileSelection) => {
    setSelection(sel);
    // A verdict on screen belongs to the previous profile — re-predict for the
    // newly selected/created profile so it never stays stuck on Sara.
    if (verdict?.dish) {
      if (rerunTimer.current) clearTimeout(rerunTimer.current);
      const dish = verdict.dish;
      rerunTimer.current = setTimeout(() => void runDishCheck(dish, sel), 500);
    }
  };

  const checkFromMenu = (dish: string) => {
    setSelectedDish(dish);
    document.getElementById("checker")?.scrollIntoView({ behavior: "smooth" });
    void runDishCheck(dish, selection);
  };

  const offline = catalog.source === "cached" && !catalogLoading;

  return (
    <div className="relative">
      {/* Toasts */}
      <div className="pointer-events-none fixed right-4 bottom-4 z-50 flex w-[min(24rem,calc(100vw-2rem))] flex-col gap-2" aria-live="polite">
        <AnimatePresence>
          {toasts.map((t) => (
            <motion.div
              key={t.id}
              initial={{ opacity: 0, y: 16, scale: 0.97 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 8 }}
              className={cn(
                "pointer-events-auto flex items-start gap-2.5 rounded-2xl p-4 text-sm font-semibold shadow-xl ring-1",
                t.kind === "ok"
                  ? "bg-pine-deep text-cream ring-pine"
                  : "bg-[#fff7e8] text-amber-deep ring-amber-deep/30",
              )}
            >
              {t.kind === "ok"
                ? <CheckCircle2 className="mt-0.5 h-4.5 w-4.5 shrink-0" aria-hidden />
                : <TriangleAlert className="mt-0.5 h-4.5 w-4.5 shrink-0" aria-hidden />}
              {t.text}
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {/* Nav */}
      <header className="sticky top-0 z-40 border-b border-pine/10 bg-cream/82 backdrop-blur-md">
        <div className="mx-auto flex min-h-16 w-full max-w-7xl items-center gap-3 px-4 sm:px-6 lg:px-8">
          <a href="#top" className="flex min-h-11 items-center gap-2.5 font-extrabold tracking-tight text-pine-deep">
            <span className="grid h-10 w-10 place-items-center rounded-2xl bg-pine text-cream shadow-md">
              <Leaf className="h-5 w-5" aria-hidden />
            </span>
            <span className="text-lg">Diet Check</span>
          </a>
          <nav className="ml-auto hidden items-center gap-1 text-sm font-semibold text-ink/70 md:flex" aria-label="Sections">
            {[
              ["#checker", "Check a dish"],
              ["#menu", "Menu"],
              ["#how", "How it works"],
            ].map(([href, label]) => (
              <a key={href} href={href} className="flex min-h-11 items-center rounded-full px-4 transition hover:bg-pine/8 hover:text-pine-deep">
                {label}
              </a>
            ))}
          </nav>
          <span className="ml-auto md:ml-3">
            {catalogLoading ? (
              <Badge tone="neutral"><Loader2 className="h-3.5 w-3.5 animate-spin" aria-hidden /> Connecting</Badge>
            ) : offline ? (
              <Badge tone="amber"><WifiOff className="h-3.5 w-3.5" aria-hidden /> Cached data</Badge>
            ) : (
              <Badge tone="green"><span className="h-2 w-2 rounded-full bg-leaf" aria-hidden /> API live</Badge>
            )}
          </span>
        </div>
      </header>

      {/* Hero */}
      <section id="top" className="relative overflow-hidden">
        <HeroCanvas />
        <div className="relative mx-auto grid w-full max-w-7xl items-center gap-10 px-4 pt-14 pb-16 sm:px-6 lg:grid-cols-[1.15fr_0.85fr] lg:px-8 lg:pt-20 lg:pb-24">
          <div>
            <motion.div initial={{ opacity: 0, y: 22 }} animate={{ opacity: 1, y: 0 }} transition={{ type: "spring", stiffness: 70, damping: 16 }}>
              <Badge tone="terra" className="px-3.5 py-1.5 text-[13px]">
                Neuro-symbolic AI · AIC372 Knowledge Representation and Reasoning
              </Badge>
              <h1 className="mt-5 text-[clamp(2.5rem,6.5vw,4.6rem)] leading-[1.02] font-extrabold tracking-tight text-pine-deep">
                Should you eat
                <span className="block text-terra">that dish?</span>
              </h1>
              <p className="mt-5 max-w-xl text-[clamp(1.02rem,1.6vw,1.2rem)] leading-relaxed text-ink/75">
                A neural network recognises the food. A knowledge base of{" "}
                <strong className="text-pine-deep">{catalog.stats.facts} facts</strong> and{" "}
                <strong className="text-pine-deep">{catalog.stats.rules} logical rules</strong>{" "}
                decides whether it fits your diet, allergies and goals, and shows
                you the complete proof behind the answer.
              </p>
              <div className="mt-7 flex flex-wrap gap-3">
                <a href="#checker">
                  <Button size="lg" variant="accent">
                    <ScanSearch className="h-5 w-5" aria-hidden />
                    Check a dish now
                  </Button>
                </a>
                <a href="#how">
                  <Button size="lg" variant="outline">
                    See how it reasons
                    <ArrowDown className="h-4.5 w-4.5" aria-hidden />
                  </Button>
                </a>
              </div>
              <div className="mt-8 flex flex-wrap gap-2" aria-label="Project statistics">
                {[
                  `${catalog.stats.facts} facts`,
                  `${catalog.stats.rules} rules`,
                  `${catalog.stats.dishes} dishes`,
                  `${Math.round(catalog.stats.cnn_accuracy * 100)}% CNN accuracy`,
                  `${catalog.stats.tests_passing}/55 tests`,
                ].map((chip) => (
                  <Badge key={chip} tone="pine" className="bg-white/70 px-3 py-1.5 text-[13px]">{chip}</Badge>
                ))}
              </div>
            </motion.div>
          </div>

          <motion.div
            initial={{ opacity: 0, y: 28, rotate: 1.5 }}
            animate={{ opacity: 1, y: 0, rotate: 0 }}
            transition={{ type: "spring", stiffness: 60, damping: 15, delay: 0.12 }}
            className="relative mx-auto w-full max-w-md lg:max-w-none"
          >
            <div className="grid grid-cols-2 gap-3">
              {[
                ["/samples/pizza_01.jpg", "Pizza"],
                ["/samples/grilled_salmon_01.jpg", "Grilled salmon"],
                ["/samples/sushi_01.jpg", "Sushi"],
                ["/samples/caesar_salad_01.jpg", "Caesar salad"],
              ].map(([src, alt], i) => (
                <img
                  key={src}
                  src={src}
                  alt={alt}
                  className={cn(
                    "aspect-[4/3] w-full rounded-[1.75rem] object-cover shadow-[0_22px_40px_-20px_rgba(58,42,20,0.55)] ring-1 ring-white/60 transition duration-300 hover:scale-[1.03]",
                    i % 2 === 1 && "translate-y-5",
                  )}
                />
              ))}
            </div>
            <div className="absolute -bottom-3 left-1/2 w-[92%] -translate-x-1/2 rounded-3xl bg-white/88 p-4 shadow-xl ring-1 ring-ink/8 backdrop-blur sm:left-auto sm:right-4 sm:w-80 sm:translate-x-0">
              <p className="text-xs font-bold tracking-wide text-ink/55 uppercase">Try the conflict case</p>
              <p className="mt-1 text-sm leading-relaxed text-ink/75">
                Pad Thai looks fine for Sara until the allergy rule fires. Rule
                R-12 decides, and the trace shows the conflict.
              </p>
              <Button
                size="sm"
                className="mt-3"
                onClick={() => {
                  const sel: ProfileSelection = { kind: "demo", demo_user: "sara" };
                  setSelection(sel);
                  setSelectedDish("pad_thai");
                  document.getElementById("checker")?.scrollIntoView({ behavior: "smooth" });
                  void runDishCheck("pad_thai", sel);
                }}
              >
                Run Sara and Pad Thai
              </Button>
            </div>
          </motion.div>
        </div>
      </section>

      {offline && (
        <div className="mx-auto w-full max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-wrap items-center gap-3 rounded-3xl bg-amber-soft/55 p-5 ring-1 ring-amber-deep/25">
            <WifiOff className="h-6 w-6 shrink-0 text-amber-deep" aria-hidden />
            <p className="min-w-56 flex-1 text-sm leading-relaxed text-ink/80">
              <strong>The reasoning API is not reachable right now.</strong> Menu,
              rules and stats below come from a cached snapshot of the same
              knowledge base. Verdicts need the live engine, so checking is
              paused rather than faked. Start the backend, then retry.
            </p>
            <Button variant="outline" onClick={() => void refreshCatalog()}>
              <RefreshCw className="h-4 w-4" aria-hidden /> Retry connection
            </Button>
          </div>
        </div>
      )}

      {/* Checker */}
      <section id="checker" className="mx-auto w-full max-w-7xl scroll-mt-20 px-4 py-16 sm:px-6 lg:px-8 lg:py-20">
        <Reveal>
          <p className="text-sm font-extrabold tracking-[0.14em] text-terra uppercase">The checker</p>
          <h2 className="mt-2 text-[clamp(1.9rem,4vw,3rem)] font-extrabold tracking-tight text-pine-deep">
            One profile, one dish, one proved verdict
          </h2>
        </Reveal>
        <div className="mt-9 grid items-start gap-10 lg:grid-cols-2">
          <Reveal className="space-y-9">
            <ProfileBuilder catalog={catalog} selection={selection} onChange={handleSelectionChange} />
            <CheckerTabs
              catalog={catalog}
              selectedDish={selectedDish}
              onSelectDish={setSelectedDish}
              onCheckDish={() => void runDishCheck(selectedDish, selection)}
              onPhoto={(s, p) => void handlePhoto(s, p)}
              photoBusy={photoBusy}
              photoStatus={photoStatus}
              preview={preview}
              checking={checking}
            />
          </Reveal>
          <div ref={verdictRef} className="scroll-mt-24 lg:sticky lg:top-24">
            <Reveal delay={0.08}>
              <VerdictPanel
                pkg={verdict}
                loading={checking}
                onPickDish={(dish) => {
                  setSelectedDish(dish);
                  void runDishCheck(dish, selection);
                }}
              />
            </Reveal>
          </div>
        </div>
      </section>

      {/* Menu */}
      <section id="menu" className="scroll-mt-16 bg-cream-deep/45 py-16 lg:py-20">
        <div className="mx-auto w-full max-w-7xl px-4 sm:px-6 lg:px-8">
          <Reveal>
            <p className="flex items-center gap-2 text-sm font-extrabold tracking-[0.14em] text-terra uppercase">
              <Database className="h-4 w-4" aria-hidden /> The knowledge base menu
            </p>
            <h2 className="mt-2 text-[clamp(1.9rem,4vw,3rem)] font-extrabold tracking-tight text-pine-deep">
              Explore all {catalog.stats.dishes} dishes
            </h2>
            <p className="mt-3 max-w-2xl leading-relaxed text-ink/70">
              Every dish here is a set of facts: cuisine, course, ingredients,
              nutrition and spice level. Tap Check it to run that dish against
              the profile you selected above.
            </p>
          </Reveal>
          <div className="mt-9">
            {catalogLoading && catalog.source === "cached" ? (
              <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3" aria-label="Loading menu">
                {Array.from({ length: 6 }).map((_, i) => <Skeleton key={i} className="h-64" />)}
              </div>
            ) : (
              <MenuExplorer catalog={catalog} onCheck={checkFromMenu} />
            )}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section id="how" className="mx-auto w-full max-w-7xl scroll-mt-16 px-4 py-16 sm:px-6 lg:px-8 lg:py-20">
        <Reveal>
          <p className="text-sm font-extrabold tracking-[0.14em] text-terra uppercase">Under the hood</p>
          <h2 className="mt-2 text-[clamp(1.9rem,4vw,3rem)] font-extrabold tracking-tight text-pine-deep">
            Neural perception, symbolic reasoning
          </h2>
          <p className="mt-3 max-w-2xl leading-relaxed text-ink/70">
            The deep learning model only names the dish. Everything after that
            is classical AI: facts, rules, unification, backward chaining with
            proof trees, and forward chaining to a fixpoint of 1,145 derived facts.
          </p>
        </Reveal>
        <div className="mt-10">
          <HowItWorks catalog={catalog} />
        </div>
      </section>

      <footer className="bg-pine-deep text-cream">
        <div className="mx-auto grid w-full max-w-7xl gap-8 px-4 py-12 sm:px-6 md:grid-cols-[1.3fr_1fr_1fr] lg:px-8">
          <div>
            <p className="flex items-center gap-2.5 text-lg font-extrabold">
              <span className="grid h-10 w-10 place-items-center rounded-2xl bg-cream/12">
                <Leaf className="h-5 w-5" aria-hidden />
              </span>
              Diet Check
            </p>
            <p className="mt-3 max-w-sm text-sm leading-relaxed text-cream/75">
              A neuro-symbolic restaurant menu and diet recommendation system.
              Not medical advice, a demonstration of knowledge representation
              and reasoning with a proof for every answer.
            </p>
          </div>
          <div className="text-sm leading-relaxed text-cream/80">
            <p className="font-extrabold text-cream">Team</p>
            <p className="mt-2">Abdul Wahid</p>
            <p>Faseeh</p>
            <p>Daniyal Badshah</p>
          </div>
          <div className="text-sm leading-relaxed text-cream/80">
            <p className="font-extrabold text-cream">Course</p>
            <p className="mt-2">AIC372 Knowledge Representation and Reasoning</p>
            <p>COMSATS University Islamabad, Attock Campus</p>
            <p>Instructor: Dr. M. Sharif</p>
          </div>
        </div>
      </footer>
    </div>
  );
}
