"use client";

import { useMemo, useState } from "react";
import {
  ArrowRight, BrainCircuit, Camera, Database, FileCheck2, Search, ShieldAlert,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Input } from "@/components/ui/input";
import { Reveal } from "@/components/reveal";
import type { Catalog } from "@/lib/api";
import { pretty } from "@/lib/utils";

const STEPS = [
  {
    icon: Camera,
    title: "1. The CNN sees",
    body: "A ResNet-18 trained on 25 Food-101 dishes recognises the photo in your browser via an int8 ONNX model. Top-3 predictions with confidences come out, nothing is uploaded.",
  },
  {
    icon: Database,
    title: "2. Predictions become facts",
    body: "The top prediction is asserted into a fresh copy of the knowledge base as symbolic facts, with its confidence and provenance kept. Below 0.60 confidence, rule R-15 marks it uncertain and no verdict is forced.",
  },
  {
    icon: BrainCircuit,
    title: "3. Rules reason",
    body: "25 hand-written logical rules run over 597 facts: diet suitability, allergy safety, calorie and protein goals, cautions and portion advice. Negation as failure, recursion and conflict priority are all in play. An allergy avoid always beats a recommendation.",
  },
  {
    icon: FileCheck2,
    title: "4. The proof is shown",
    body: "Backward chaining returns not just a verdict but its proof tree, printed as the reasoning trace. If neither verdict can be proved, the system says uncertain instead of guessing.",
  },
];

export function HowItWorks({ catalog }: { catalog: Catalog }) {
  const [query, setQuery] = useState("");
  const rules = useMemo(
    () => catalog.rules.filter((r) =>
      `${r.id} ${r.name} ${r.description}`.toLowerCase().includes(query.toLowerCase())),
    [catalog.rules, query],
  );

  return (
    <div className="space-y-14">
      <div className="grid gap-5 md:grid-cols-2 xl:grid-cols-4">
        {STEPS.map((step, i) => (
          <Reveal key={step.title} delay={i * 0.08} className="relative">
            <div className="h-full rounded-3xl bg-white/65 p-6 ring-1 ring-ink/6 transition hover:-translate-y-1 hover:bg-white/85 hover:shadow-lg">
              <span className="grid h-13 w-13 place-items-center rounded-2xl bg-pine text-cream shadow-md">
                <step.icon className="h-6 w-6" aria-hidden />
              </span>
              <h3 className="mt-4 text-lg font-extrabold text-ink">{step.title}</h3>
              <p className="mt-2 text-sm leading-relaxed text-ink/70">{step.body}</p>
            </div>
            {i < STEPS.length - 1 && (
              <ArrowRight className="absolute top-1/2 -right-4 z-10 hidden h-6 w-6 -translate-y-1/2 text-terra xl:block" aria-hidden />
            )}
          </Reveal>
        ))}
      </div>

      <Reveal>
        <div className="grid items-start gap-8 lg:grid-cols-[1fr_1.4fr]">
          <div>
            <h3 className="text-[clamp(1.5rem,3vw,2rem)] font-extrabold tracking-tight text-pine-deep">
              Explore the 25 rules
            </h3>
            <p className="mt-3 leading-relaxed text-ink/70">
              Every rule is data in the knowledge base, not code paths. Search
              them by name or idea, for example allergy, recursion or conflict.
              The same rules produce every verdict on this page.
            </p>
            <div className="relative mt-5 max-w-md">
              <Search className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-ink/40" aria-hidden />
              <Input
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Search rules, try R-12 or allergy"
                aria-label="Search rules"
                className="pl-10"
              />
            </div>
            <dl className="mt-7 grid grid-cols-2 gap-4">
              {[
                [`${catalog.stats.facts}`, "knowledge base facts"],
                [`${catalog.stats.rules}`, "logical rules"],
                [`${catalog.stats.dishes}`, "dishes on the menu"],
                [`${Math.round(catalog.stats.cnn_accuracy * 100)}%`, "CNN top-1 accuracy, 2,500 test images"],
                [`${catalog.stats.tests_passing}/55`, "pytest tests passing"],
                ["1,145", "facts derived by forward chaining"],
              ].map(([value, label]) => (
                <div key={label} className="rounded-3xl bg-pine/7 p-4 ring-1 ring-pine/10">
                  <dt className="order-2 mt-1 block text-[13px] font-medium text-ink/65">{label}</dt>
                  <dd className="text-2xl font-extrabold text-pine-deep">{value}</dd>
                </div>
              ))}
            </dl>
          </div>

          <ol className="max-h-[38rem] space-y-2.5 overflow-y-auto pr-1" aria-label="All 25 rules">
            {rules.map((rule) => (
              <li
                key={rule.id}
                className="rounded-3xl bg-white/70 p-4.5 ring-1 ring-ink/6 transition hover:bg-white hover:shadow-md sm:p-5"
              >
                <div className="flex flex-wrap items-center gap-2.5">
                  <Badge tone="terra">{rule.id}</Badge>
                  <span className="font-mono text-sm font-bold text-pine-deep">{rule.name}</span>
                  <span className="ml-auto text-xs font-semibold text-ink/50">
                    {rule.clauses} {rule.clauses === 1 ? "clause" : "clauses"}
                  </span>
                </div>
                <p className="mt-2 text-sm leading-relaxed text-ink/72">{rule.description}</p>
              </li>
            ))}
            {!rules.length && (
              <li className="rounded-3xl bg-white/60 p-6 text-ink/65">
                No rule matches that search.
              </li>
            )}
          </ol>
        </div>
      </Reveal>

      <Reveal>
        <div className="rounded-3xl bg-amber-soft/45 p-6 ring-1 ring-amber-deep/20 sm:p-7">
          <h3 className="flex items-center gap-2.5 text-lg font-extrabold text-amber-deep">
            <ShieldAlert className="h-5 w-5" aria-hidden />
            Honest limitations
          </h3>
          <ul className="mt-3 grid gap-2.5 text-sm leading-relaxed text-ink/75 md:grid-cols-2">
            <li>The CNN knows 25 dishes and reaches {Math.round(catalog.stats.cnn_accuracy * 100)}% top-1 accuracy. Lookalike dishes can be confused, which is exactly why low confidence returns uncertain.</li>
            <li>Nutrition values are plausible per-serving figures from standard public tables, stored as facts. A real restaurant portion will differ.</li>
            <li>Ingredient lists name the distinguishing ingredients of each dish, not every trace component a kitchen might add.</li>
            <li>This is a course project demonstrating knowledge representation and reasoning. It is not medical advice. For allergies or conditions, always confirm with the restaurant and your clinician.</li>
          </ul>
          <p className="mt-4 text-sm text-ink/65">
            Based on the NutriRec problem from Deng and Tu, IEEE Access 2026, with the
            paper&apos;s LLM core openly replaced by our symbolic layer: CNN plus
            knowledge base, rules and a hand-built inference engine.
          </p>
        </div>
      </Reveal>
    </div>
  );
}
