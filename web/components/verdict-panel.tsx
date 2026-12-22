"use client";

import { useState } from "react";
import {
  AlertTriangle, CheckCircle2, ChevronDown, Flame, HelpCircle,
  Scale, Sparkles, XCircle,
} from "lucide-react";
import { AnimatePresence, motion } from "motion/react";
import { Badge } from "@/components/ui/badge";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import type { VerdictPackage } from "@/lib/types";
import { cn, pretty } from "@/lib/utils";

const VERDICT_STYLE = {
  recommended: {
    label: "Recommended",
    icon: CheckCircle2,
    panel: "bg-leaf/12 ring-leaf/35",
    text: "text-leaf-deep",
    bar: "bg-leaf",
  },
  avoid: {
    label: "Avoid",
    icon: XCircle,
    panel: "bg-clay/10 ring-clay/35",
    text: "text-clay-deep",
    bar: "bg-clay",
  },
  uncertain: {
    label: "Uncertain",
    icon: HelpCircle,
    panel: "bg-amber-soft/55 ring-amber-deep/30",
    text: "text-amber-deep",
    bar: "bg-terra",
  },
} as const;

function NutritionBars({ pkg }: { pkg: VerdictPackage }) {
  const n = pkg.dish_detail?.nutrition;
  if (!n) return null;
  const rows: [string, number | undefined, number, string][] = [
    ["Calories", n.calories_kcal, 1000, "kcal"],
    ["Protein", n.protein_g, 60, "g"],
    ["Carbs", n.carbs_g, 120, "g"],
    ["Fat", n.fat_g, 60, "g"],
    ["Sugar", n.sugar_g, 60, "g"],
    ["Sodium", n.sodium_mg, 2000, "mg"],
    ["Fibre", n.fibre_g, 15, "g"],
  ];
  return (
    <div className="grid gap-x-8 gap-y-3 sm:grid-cols-2">
      {rows.filter(([, v]) => v !== undefined).map(([label, value, max, unit]) => (
        <div key={label}>
          <div className="mb-1 flex items-baseline justify-between text-sm">
            <span className="font-medium text-ink/70">{label}</span>
            <span className="font-bold text-ink">{value} {unit}</span>
          </div>
          <Progress value={((value ?? 0) / max) * 100} barClassName="bg-pine/80" />
        </div>
      ))}
    </div>
  );
}

function DishChips({
  title, dishes, onPick, tone,
}: {
  title: string;
  dishes: string[];
  onPick: (dish: string) => void;
  tone: "green" | "pine" | "neutral";
}) {
  if (!dishes.length) return null;
  return (
    <div>
      <p className="mb-2 text-xs font-bold tracking-wide text-ink/55 uppercase">{title}</p>
      <div className="flex flex-wrap gap-2">
        {dishes.slice(0, 14).map((dish) => (
          <button
            key={dish}
            onClick={() => onPick(dish)}
            className="min-h-11 rounded-full transition hover:-translate-y-0.5 focus-visible:outline-2 focus-visible:outline-terra"
            title={`Check ${pretty(dish)} for this profile`}
          >
            <Badge tone={tone} className="min-h-9 px-3.5 text-[13px]">{pretty(dish)}</Badge>
          </button>
        ))}
        {dishes.length > 14 && (
          <span className="inline-flex min-h-9 items-center text-sm text-ink/55">
            and {dishes.length - 14} more in the menu below
          </span>
        )}
      </div>
    </div>
  );
}

export function VerdictPanel({
  pkg, loading, onPickDish,
}: {
  pkg: VerdictPackage | null;
  loading: boolean;
  onPickDish: (dish: string) => void;
}) {
  const [traceOpen, setTraceOpen] = useState(false);

  if (loading) {
    return (
      <div aria-live="polite" className="space-y-4">
        <Skeleton className="h-28 w-full" />
        <Skeleton className="h-5 w-2/3" />
        <Skeleton className="h-5 w-1/2" />
        <p className="text-sm font-medium text-ink/60">
          Running backward chaining over the knowledge base
        </p>
      </div>
    );
  }

  if (!pkg) {
    return (
      <div className="flex min-h-56 flex-col items-start justify-center gap-3 rounded-3xl border-2 border-dashed border-pine/25 bg-white/40 p-6">
        <Sparkles className="h-8 w-8 text-terra" aria-hidden />
        <p className="max-w-md text-base leading-relaxed text-ink/70">
          Pick a profile and a dish, or drop a photo. The verdict, cautions,
          portion advice, alternatives and the full proof trace will appear here.
        </p>
      </div>
    );
  }

  const style = VERDICT_STYLE[pkg.verdict_label];
  const Icon = style.icon;
  const uncertainPhoto = pkg.mode === "image" && pkg.uncertain;

  return (
    <AnimatePresence mode="wait">
      <motion.div
        key={`${pkg.dish}-${pkg.user}-${pkg.verdict_label}-${pkg.confidence ?? ""}`}
        initial={{ opacity: 0, y: 16, scale: 0.99 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        exit={{ opacity: 0, y: -8 }}
        transition={{ type: "spring", stiffness: 120, damping: 18 }}
        className="space-y-6"
        aria-live="polite"
      >
        <div className={cn("rounded-3xl p-6 ring-1 sm:p-7", style.panel)}>
          <div className="flex flex-wrap items-center gap-4">
            <span className={cn("grid h-14 w-14 shrink-0 place-items-center rounded-2xl bg-white/80 shadow-sm", style.text)}>
              <Icon className="h-8 w-8" aria-hidden />
            </span>
            <div className="min-w-0">
              <p className={cn("text-[clamp(1.6rem,4vw,2.3rem)] leading-none font-extrabold tracking-tight uppercase", style.text)}>
                {style.label}
              </p>
              <p className="mt-1.5 text-base font-medium text-ink/75">
                {pkg.dish
                  ? <>{pretty(pkg.dish)} for {pretty(pkg.user)}</>
                  : <>No dish matched for {pretty(pkg.user)}</>}
                {pkg.calories != null && (
                  <span className="ml-2 inline-flex items-center gap-1 font-semibold text-ink/60">
                    <Flame className="h-4 w-4 text-terra" aria-hidden />
                    {pkg.calories} kcal
                  </span>
                )}
              </p>
            </div>
            {pkg.daily_pick && <Badge tone="terra" className="ml-auto">Daily pick</Badge>}
          </div>

          {pkg.predictions.length > 0 && (
            <div className="mt-6 space-y-3">
              <p className="text-xs font-bold tracking-wide text-ink/55 uppercase">
                Photo recognition, top 3
              </p>
              {pkg.predictions.map((p) => (
                <div key={p.label} className="grid grid-cols-[minmax(0,9rem)_1fr_3.5rem] items-center gap-3">
                  <span className="truncate text-sm font-semibold text-ink">{pretty(p.label)}</span>
                  <Progress value={p.confidence * 100} barClassName={style.bar} />
                  <span className="text-right text-sm font-bold text-ink">
                    {Math.round(p.confidence * 100)}%
                  </span>
                </div>
              ))}
              {uncertainPhoto && (
                <p className="flex items-start gap-2 rounded-2xl bg-white/70 p-3.5 text-sm leading-relaxed text-amber-deep">
                  <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0" aria-hidden />
                  Top confidence is below the 0.60 threshold, so rule R-15 marks
                  this prediction uncertain and no verdict is derived. That is
                  the honest answer, not a failure. Try a clearer photo or pick
                  the dish from the menu.
                </p>
              )}
            </div>
          )}

          {pkg.verdict_label === "uncertain" && !uncertainPhoto && pkg.dish && (
            <p className="mt-4 max-w-2xl text-sm leading-relaxed text-ink/70">
              Neither a recommendation nor an avoid conclusion could be proved
              for this profile, so the engine withholds a verdict instead of
              guessing. The trace below shows exactly where the proof stopped.
            </p>
          )}
        </div>

        {(pkg.cautions.length > 0 || pkg.portion_advice.length > 0) && (
          <div className="grid gap-4 sm:grid-cols-2">
            {pkg.cautions.length > 0 && (
              <div className="rounded-3xl bg-white/70 p-5 ring-1 ring-ink/6">
                <p className="mb-2.5 flex items-center gap-2 text-sm font-bold text-clay-deep">
                  <AlertTriangle className="h-4 w-4" aria-hidden /> Cautions
                </p>
                <ul className="space-y-1.5 text-sm text-ink/75">
                  {pkg.cautions.map((c) => <li key={c}>{pretty(c)}</li>)}
                </ul>
              </div>
            )}
            {pkg.portion_advice.length > 0 && (
              <div className="rounded-3xl bg-white/70 p-5 ring-1 ring-ink/6">
                <p className="mb-2.5 flex items-center gap-2 text-sm font-bold text-pine-deep">
                  <Scale className="h-4 w-4" aria-hidden /> Portion advice
                </p>
                <ul className="space-y-1.5 text-sm text-ink/75">
                  {pkg.portion_advice.map((a) => <li key={a}>{pretty(a)}</li>)}
                </ul>
              </div>
            )}
          </div>
        )}

        {pkg.dish_detail && (
          <div>
            <p className="mb-3 text-xs font-bold tracking-wide text-ink/55 uppercase">
              Nutrition per serving, from the knowledge base
            </p>
            <NutritionBars pkg={pkg} />
            <p className="mt-3 text-sm text-ink/60">
              Ingredients: {pkg.dish_detail.ingredients.map(pretty).join(", ")}
            </p>
          </div>
        )}

        <DishChips
          title={`Alternatives (${pkg.alternatives_kind})`}
          dishes={pkg.alternatives}
          onPick={onPickDish}
          tone="green"
        />
        <DishChips
          title="Strong meal candidates for this profile (R-17)"
          dishes={pkg.meal_candidates.high}
          onPick={onPickDish}
          tone="pine"
        />
        <DishChips
          title="Also acceptable (R-18)"
          dishes={pkg.meal_candidates.ok}
          onPick={onPickDish}
          tone="neutral"
        />

        <div className="overflow-hidden rounded-3xl bg-pine-deep text-cream shadow-[0_20px_44px_-24px_rgba(20,61,43,0.7)]">
          <button
            onClick={() => setTraceOpen((v) => !v)}
            aria-expanded={traceOpen}
            className="flex min-h-14 w-full items-center justify-between gap-3 px-5 text-left font-bold focus-visible:outline-2 focus-visible:outline-terra sm:px-6"
          >
            <span>Reasoning trace, the actual proof</span>
            <ChevronDown
              className={cn("h-5 w-5 shrink-0 transition-transform", traceOpen && "rotate-180")}
              aria-hidden
            />
          </button>
          <AnimatePresence initial={false}>
            {traceOpen && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: "auto", opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                transition={{ duration: 0.28, ease: "easeInOut" }}
              >
                <pre className="max-h-[28rem] overflow-auto px-5 pb-6 font-mono text-[12.5px] leading-relaxed whitespace-pre-wrap text-cream/90 sm:px-6">
                  {pkg.explanation}
                </pre>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </motion.div>
    </AnimatePresence>
  );
}
