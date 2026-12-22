"use client";

import { useMemo, useState } from "react";
import { ArrowUpDown, Flame, Search } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Reveal } from "@/components/reveal";
import { SAMPLES } from "@/components/checker";
import type { Catalog } from "@/lib/api";
import { cn, pretty } from "@/lib/utils";

const PHOTO_BY_DISH = new Map(SAMPLES.map((s) => [s.dish, s.src]));
const SORTS = ["name", "calories_low", "calories_high", "protein_high"] as const;

export function MenuExplorer({
  catalog, onCheck,
}: {
  catalog: Catalog;
  onCheck: (dish: string) => void;
}) {
  const [query, setQuery] = useState("");
  const [cuisine, setCuisine] = useState("all");
  const [sort, setSort] = useState<(typeof SORTS)[number]>("name");

  const cuisines = useMemo(
    () => ["all", ...Array.from(new Set(catalog.dishes.map((d) => d.cuisine))).sort()],
    [catalog.dishes],
  );

  const visible = useMemo(() => {
    const filtered = catalog.dishes.filter((d) =>
      (cuisine === "all" || d.cuisine === cuisine) &&
      (d.name.toLowerCase().includes(query.toLowerCase()) ||
        d.ingredients.some((i) => i.replace(/_/g, " ").includes(query.toLowerCase()))),
    );
    const by = {
      name: (a: typeof filtered[number], b: typeof filtered[number]) => a.name.localeCompare(b.name),
      calories_low: (a: typeof filtered[number], b: typeof filtered[number]) =>
        (a.nutrition.calories_kcal ?? 0) - (b.nutrition.calories_kcal ?? 0),
      calories_high: (a: typeof filtered[number], b: typeof filtered[number]) =>
        (b.nutrition.calories_kcal ?? 0) - (a.nutrition.calories_kcal ?? 0),
      protein_high: (a: typeof filtered[number], b: typeof filtered[number]) =>
        (b.nutrition.protein_g ?? 0) - (a.nutrition.protein_g ?? 0),
    }[sort];
    return [...filtered].sort(by);
  }, [catalog.dishes, cuisine, query, sort]);

  return (
    <div className="space-y-6">
      <div className="grid gap-3 sm:grid-cols-[1fr_11rem_13rem]">
        <div className="relative">
          <Search className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-ink/40" aria-hidden />
          <Input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search 33 dishes or ingredients"
            aria-label="Search the menu"
            className="pl-10"
          />
        </div>
        <Select options={cuisines} value={cuisine} onChange={(e) => setCuisine(e.target.value)} aria-label="Cuisine" />
        <div className="relative">
          <ArrowUpDown className="pointer-events-none absolute top-1/2 left-3.5 z-10 h-4 w-4 -translate-y-1/2 text-ink/40" aria-hidden />
          <select
            value={sort}
            onChange={(e) => setSort(e.target.value as typeof sort)}
            aria-label="Sort dishes"
            className="min-h-11 w-full appearance-none rounded-2xl border border-ink/12 bg-white/85 pr-4 pl-10 text-sm font-medium text-ink transition focus:border-pine/50 focus:outline-none focus:ring-4 focus:ring-pine/12"
          >
            <option value="name">Sort: name</option>
            <option value="calories_low">Sort: calories, low first</option>
            <option value="calories_high">Sort: calories, high first</option>
            <option value="protein_high">Sort: protein, high first</option>
          </select>
        </div>
      </div>

      <p className="text-sm font-medium text-ink/60" aria-live="polite">
        Showing {visible.length} of {catalog.dishes.length} dishes
        {catalog.source === "cached" && " from cached knowledge base data"}
      </p>

      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {visible.map((dish, i) => {
          const photo = PHOTO_BY_DISH.get(dish.id);
          return (
            <Reveal key={dish.id} delay={Math.min(i % 6, 5) * 0.05}>
              <article className="group flex h-full flex-col overflow-hidden rounded-3xl bg-white/75 shadow-[0_16px_36px_-24px_rgba(58,42,20,0.4)] ring-1 ring-ink/6 transition-all duration-300 hover:-translate-y-1 hover:shadow-[0_26px_44px_-24px_rgba(58,42,20,0.45)]">
                {photo ? (
                  <div className="relative h-36 overflow-hidden">
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img src={photo} alt={dish.name} loading="lazy" className="h-full w-full object-cover transition duration-500 group-hover:scale-108" />
                    <span className="absolute inset-0 bg-gradient-to-t from-pine-deep/55 via-transparent to-transparent" />
                    <span className="absolute bottom-3 left-4 text-lg font-extrabold text-white drop-shadow">{dish.name}</span>
                  </div>
                ) : (
                  <div className="flex h-36 items-end bg-gradient-to-br from-pine/85 via-pine to-terra/70 p-4">
                    <span className="text-lg font-extrabold text-cream">{dish.name}</span>
                  </div>
                )}
                <div className="flex flex-1 flex-col gap-3 p-4">
                  <div className="flex flex-wrap gap-1.5">
                    <Badge tone="pine">{pretty(dish.cuisine)}</Badge>
                    <Badge tone="neutral">{pretty(dish.course)}</Badge>
                    {dish.spicy_level ? <Badge tone="terra">Spicy {dish.spicy_level}/3</Badge> : null}
                  </div>
                  <p className="text-[13px] leading-relaxed text-ink/65">
                    {dish.ingredients.map(pretty).join(", ")}
                  </p>
                  <div className="mt-auto flex items-center justify-between gap-2 pt-1">
                    <span className="inline-flex items-center gap-1 text-sm font-bold text-ink">
                      <Flame className="h-4 w-4 text-terra" aria-hidden />
                      {dish.nutrition.calories_kcal} kcal
                      <span className="font-semibold text-ink/55">· {dish.nutrition.protein_g}g protein</span>
                    </span>
                    <button
                      onClick={() => onCheck(dish.id)}
                      className={cn(
                        "min-h-11 shrink-0 rounded-full bg-pine px-4 text-sm font-bold text-cream",
                        "transition hover:bg-pine-deep focus-visible:outline-2 focus-visible:outline-terra",
                      )}
                    >
                      Check it
                    </button>
                  </div>
                </div>
              </article>
            </Reveal>
          );
        })}
      </div>
      {!visible.length && (
        <p className="rounded-3xl bg-white/60 p-6 text-center text-ink/65">
          Nothing in the knowledge base matches that. Clear the search to see all 33 dishes.
        </p>
      )}
    </div>
  );
}
