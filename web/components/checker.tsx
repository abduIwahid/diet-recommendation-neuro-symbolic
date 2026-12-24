"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import {
  Camera, Check, Flame, ImageUp, Loader2, Search, UtensilsCrossed, UserRound,
} from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input, Label } from "@/components/ui/input";
import { Select } from "@/components/ui/select";
import { Slider } from "@/components/ui/slider";
import { Tabs } from "@/components/ui/tabs";
import type { Catalog } from "@/lib/api";
import type { CustomProfile, ProfileSelection } from "@/lib/types";
import { cn, pretty } from "@/lib/utils";

export const SAMPLES: { dish: string; src: string }[] = [
  "pizza", "hamburger", "sushi", "ramen", "pho", "tacos",
  "caesar_salad", "grilled_salmon", "steak", "pancakes",
  "chocolate_cake", "ice_cream",
].map((dish) => ({ dish, src: `/samples/${dish}_01.jpg` }));

const PROFILE_BLURB: Record<string, string> = {
  ali: "Vegetarian, building muscle",
  sara: "Nut allergy, weight loss, hypertension",
  bilal: "Diabetic diet, maintenance, diabetes",
};

export function ProfileBuilder({
  catalog, selection, onChange,
}: {
  catalog: Catalog;
  selection: ProfileSelection;
  onChange: (sel: ProfileSelection) => void;
}) {
  const [custom, setCustom] = useState<CustomProfile>({
    diet: "vegetarian", goal: "maintenance", conditions: ["none"],
    allergy: "none", bmi: 24,
  });
  const [profileName, setProfileName] = useState("");
  const [saved, setSaved] = useState<{ name: string; profile: CustomProfile }[]>([]);
  useEffect(() => {
    try {
      const raw = localStorage.getItem("diet-check-profiles");
      if (raw) setSaved(JSON.parse(raw));
    } catch { /* ignore */ }
  }, []);
  const persist = (next: { name: string; profile: CustomProfile }[]) => {
    setSaved(next);
    try { localStorage.setItem("diet-check-profiles", JSON.stringify(next)); } catch { /* ignore */ }
  };
  const saveProfile = () => {
    const name = profileName.trim() || `Profile ${saved.length + 1}`;
    persist([...saved.filter((s) => s.name !== name), { name, profile: custom }]);
    setProfileName("");
    onChange({ kind: "custom", custom_profile: custom });
  };

  const applyCustom = (next: CustomProfile) => {
    setCustom(next);
    onChange({ kind: "custom", custom_profile: next });
  };

  const toggleCondition = (condition: string) => {
    let conditions: string[];
    if (condition === "none") conditions = ["none"];
    else {
      const rest = custom.conditions.filter((c) => c !== "none" && c !== condition);
      conditions = custom.conditions.includes(condition) ? rest : [...rest, condition];
      if (!conditions.length) conditions = ["none"];
    }
    applyCustom({ ...custom, conditions });
  };

  return (
    <div className="space-y-5">
      <div>
        <p className="mb-3 flex items-center gap-2 text-sm font-bold text-ink">
          <UserRound className="h-4 w-4 text-terra" aria-hidden />
          1. Who is eating?
        </p>
        <div className="grid gap-3 sm:grid-cols-3">
          {catalog.demoUsers.map((user) => {
            const active = selection.kind === "demo" && selection.demo_user === user.id;
            return (
              <button
                key={user.id}
                onClick={() => onChange({ kind: "demo", demo_user: user.id })}
                aria-pressed={active}
                className={cn(
                  "min-h-11 rounded-3xl p-4 text-left ring-1 transition-all duration-200",
                  "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-terra",
                  active
                    ? "bg-pine text-cream shadow-[0_16px_32px_-16px_rgba(20,61,43,0.65)] ring-pine"
                    : "bg-white/70 ring-ink/8 hover:-translate-y-0.5 hover:bg-white hover:shadow-md",
                )}
              >
                <span className="flex items-center justify-between">
                  <span className="text-lg font-extrabold">{user.name}</span>
                  {active && <Check className="h-5 w-5" aria-hidden />}
                </span>
                <span className={cn("mt-1 block text-[13px] leading-snug", active ? "text-cream/85" : "text-ink/65")}>
                  {PROFILE_BLURB[user.id] ?? pretty(user.diet)}
                </span>
                <span className={cn("mt-2 block text-xs font-semibold", active ? "text-cream/70" : "text-ink/50")}>
                  BMI {user.bmi} · age {user.age}
                </span>
              </button>
            );
          })}
        </div>
        <button
          onClick={() => onChange({ kind: "custom", custom_profile: custom })}
          aria-pressed={selection.kind === "custom"}
          className={cn(
            "mt-3 min-h-11 w-full rounded-full px-5 text-sm font-bold ring-1 transition",
            "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-terra",
            selection.kind === "custom"
              ? "bg-terra text-white ring-terra"
              : "bg-white/60 text-terra-deep ring-terra/35 hover:bg-white",
          )}
        >
          Build a custom profile instead
        </button>
        {saved.length > 0 && (
          <div className="mt-3 flex flex-wrap gap-2">
            {saved.map((s) => (
              <span key={s.name} className="inline-flex items-center gap-1 rounded-full bg-white/70 py-1 pr-1 pl-4 ring-1 ring-ink/10">
                <button
                  className="min-h-9 text-sm font-bold text-pine-deep"
                  onClick={() => { setCustom(s.profile); onChange({ kind: "custom", custom_profile: s.profile }); }}
                >
                  {s.name}
                </button>
                <button
                  aria-label={`Delete ${s.name}`}
                  className="min-h-9 min-w-9 rounded-full text-ink/50 hover:bg-ink/5"
                  onClick={() => persist(saved.filter((x) => x.name !== s.name))}
                >
                  ×
                </button>
              </span>
            ))}
          </div>
        )}
      </div>

      {selection.kind === "custom" && (
        <div className="space-y-4 rounded-3xl bg-white/60 p-5 ring-1 ring-ink/6">
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="space-y-1.5">
              <Label htmlFor="diet">Diet</Label>
              <Select id="diet" options={catalog.options.diets} value={custom.diet}
                onChange={(e) => applyCustom({ ...custom, diet: e.target.value })} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="goal">Goal</Label>
              <Select id="goal" options={catalog.options.goals} value={custom.goal}
                onChange={(e) => applyCustom({ ...custom, goal: e.target.value })} />
            </div>
            <div className="space-y-1.5">
              <Label htmlFor="allergy">Allergy</Label>
              <Select id="allergy" options={catalog.options.allergies} value={custom.allergy}
                onChange={(e) => applyCustom({ ...custom, allergy: e.target.value })} />
            </div>
          </div>
          <div>
            <Label>Health conditions</Label>
            <div className="mt-2 flex flex-wrap gap-2">
              {catalog.options.conditions.map((condition) => {
                const active = custom.conditions.includes(condition);
                return (
                  <button
                    key={condition}
                    onClick={() => toggleCondition(condition)}
                    aria-pressed={active}
                    className={cn(
                      "min-h-11 rounded-full px-4 text-sm font-semibold ring-1 transition",
                      "focus-visible:outline-2 focus-visible:outline-terra",
                      active
                        ? "bg-pine text-cream ring-pine"
                        : "bg-white/80 text-ink/70 ring-ink/12 hover:ring-pine/40",
                    )}
                  >
                    {pretty(condition)}
                  </button>
                );
              })}
            </div>
          </div>
          <div>
            <div className="flex items-baseline justify-between">
              <Label htmlFor="bmi">BMI</Label>
              <span className="text-lg font-extrabold text-pine-deep">{custom.bmi.toFixed(1)}</span>
            </div>
            <Slider
              id="bmi" min={14} max={45} step={0.1} value={custom.bmi}
              onChange={(e) => applyCustom({ ...custom, bmi: Number(e.target.value) })}
            />
            <p className="text-xs text-ink/55">
              Asserted into the knowledge base as user facts at runtime. Recommendations
              update for this profile automatically.
            </p>
          </div>
          <div className="flex flex-wrap items-end gap-3">
            <div className="min-w-48 flex-1 space-y-1.5">
              <Label htmlFor="profile-name">Profile name</Label>
              <Input id="profile-name" placeholder="e.g. Ahmed" value={profileName}
                onChange={(e) => setProfileName(e.target.value)} />
            </div>
            <Button type="button" onClick={saveProfile}>Save profile</Button>
          </div>
        </div>
      )}
    </div>
  );
}

export function DishPicker({
  catalog, selectedDish, onSelect,
}: {
  catalog: Catalog;
  selectedDish: string;
  onSelect: (dish: string) => void;
}) {
  const [query, setQuery] = useState("");
  const [cuisine, setCuisine] = useState("all");
  const cuisines = useMemo(
    () => ["all", ...Array.from(new Set(catalog.dishes.map((d) => d.cuisine))).sort()],
    [catalog.dishes],
  );
  const visible = catalog.dishes.filter((d) =>
    (cuisine === "all" || d.cuisine === cuisine) &&
    (d.name.toLowerCase().includes(query.toLowerCase()) ||
      d.ingredients.some((i) => i.includes(query.toLowerCase().replace(/ /g, "_")))),
  );

  return (
    <div className="space-y-4">
      <div className="grid gap-3 sm:grid-cols-[1fr_12rem]">
        <div className="relative">
          <Search className="pointer-events-none absolute top-1/2 left-3.5 h-4 w-4 -translate-y-1/2 text-ink/40" aria-hidden />
          <Input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search dishes or ingredients, try peanut"
            aria-label="Search dishes"
            className="pl-10"
          />
        </div>
        <Select
          options={cuisines}
          value={cuisine}
          onChange={(e) => setCuisine(e.target.value)}
          aria-label="Filter by cuisine"
        />
      </div>
      <div className="grid max-h-[26rem] gap-2 overflow-y-auto pr-1 sm:grid-cols-2">
        {visible.map((dish) => {
          const active = dish.id === selectedDish;
          return (
            <button
              key={dish.id}
              onClick={() => onSelect(dish.id)}
              aria-pressed={active}
              className={cn(
                "min-h-11 rounded-2xl p-3.5 text-left ring-1 transition-all",
                "focus-visible:outline-2 focus-visible:outline-terra",
                active
                  ? "bg-pine text-cream shadow-md ring-pine"
                  : "bg-white/70 ring-ink/7 hover:bg-white hover:shadow-sm",
              )}
            >
              <span className="flex items-center justify-between gap-2">
                <span className="font-bold">{dish.name}</span>
                <span className={cn("inline-flex shrink-0 items-center gap-1 text-xs font-bold", active ? "text-cream/85" : "text-terra-deep")}>
                  <Flame className="h-3.5 w-3.5" aria-hidden />
                  {dish.nutrition.calories_kcal} kcal
                </span>
              </span>
              <span className={cn("mt-0.5 block text-[13px]", active ? "text-cream/80" : "text-ink/60")}>
                {pretty(dish.cuisine)} · {pretty(dish.course)} · {dish.nutrition.protein_g}g protein
                {dish.spicy_level ? ` · spicy ${dish.spicy_level}/3` : ""}
              </span>
            </button>
          );
        })}
        {!visible.length && (
          <p className="p-4 text-sm text-ink/60">No dish matches that search in the knowledge base.</p>
        )}
      </div>
    </div>
  );
}

export function PhotoPicker({
  onPhoto, busy, status, preview,
}: {
  onPhoto: (source: Blob | string, previewUrl: string) => void;
  busy: boolean;
  status: string;
  preview: string | null;
}) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);

  const handleFile = (file: File | undefined) => {
    if (!file) return;
    onPhoto(file, URL.createObjectURL(file));
  };

  return (
    <div className="space-y-4">
      <div
        role="button"
        tabIndex={0}
        aria-label="Upload a dish photo"
        onClick={() => inputRef.current?.click()}
        onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") inputRef.current?.click(); }}
        onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          handleFile(e.dataTransfer.files?.[0]);
        }}
        className={cn(
          "grid cursor-pointer place-items-center rounded-3xl border-2 border-dashed p-6 text-center transition-all",
          "focus-visible:outline-2 focus-visible:outline-terra",
          dragging ? "border-terra bg-terra/8 scale-[1.01]" : "border-pine/30 bg-white/45 hover:bg-white/70",
        )}
      >
        {preview ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img src={preview} alt="Your dish" className="max-h-64 w-auto rounded-2xl object-cover shadow-lg" />
        ) : (
          <div className="py-4">
            <span className="mx-auto grid h-16 w-16 place-items-center rounded-full bg-pine/10 text-pine">
              <ImageUp className="h-8 w-8" aria-hidden />
            </span>
            <p className="mt-4 text-lg font-bold text-ink">Drop a dish photo here</p>
            <p className="mt-1 text-sm text-ink/60">
              or tap to browse. Recognition runs in your browser, the photo never leaves this device.
            </p>
          </div>
        )}
        <input
          ref={inputRef}
          type="file"
          accept="image/*"
          className="hidden"
          onChange={(e) => handleFile(e.target.files?.[0])}
        />
      </div>

      {busy && (
        <p className="flex items-center gap-2 text-sm font-semibold text-pine-deep" aria-live="polite">
          <Loader2 className="h-4 w-4 animate-spin" aria-hidden />
          {status || "Working on it"}
        </p>
      )}

      <div>
        <p className="mb-2.5 text-xs font-bold tracking-wide text-ink/55 uppercase">
          No photo handy? Try a sample
        </p>
        <div className="grid grid-cols-4 gap-2 sm:grid-cols-6">
          {SAMPLES.map((sample) => (
            <button
              key={sample.dish}
              disabled={busy}
              onClick={() => onPhoto(sample.src, sample.src)}
              className="group relative min-h-11 overflow-hidden rounded-2xl ring-1 ring-ink/10 transition hover:-translate-y-0.5 hover:shadow-lg focus-visible:outline-2 focus-visible:outline-terra disabled:opacity-50"
              title={`Recognise the ${pretty(sample.dish)} sample`}
            >
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={sample.src} alt={pretty(sample.dish)} className="aspect-square w-full object-cover transition duration-300 group-hover:scale-110" loading="lazy" />
              <span className="absolute inset-x-0 bottom-0 bg-gradient-to-t from-black/70 to-transparent px-1.5 pt-4 pb-1 text-left text-[10px] leading-tight font-bold text-white">
                {pretty(sample.dish)}
              </span>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

export function CheckerTabs({
  catalog, selectedDish, onSelectDish, onCheckDish, onPhoto, photoBusy, photoStatus, preview, checking,
}: {
  catalog: Catalog;
  selectedDish: string;
  onSelectDish: (dish: string) => void;
  onCheckDish: () => void;
  onPhoto: (source: Blob | string, previewUrl: string) => void;
  photoBusy: boolean;
  photoStatus: string;
  preview: string | null;
  checking: boolean;
}) {
  const [tab, setTab] = useState("menu");
  return (
    <div className="space-y-5">
      <p className="flex items-center gap-2 text-sm font-bold text-ink">
        <UtensilsCrossed className="h-4 w-4 text-terra" aria-hidden />
        2. What is on the plate?
      </p>
      <Tabs
        value={tab}
        onValueChange={setTab}
        items={[
          { value: "menu", label: <><UtensilsCrossed className="h-4 w-4" aria-hidden /> Menu dish</> },
          { value: "photo", label: <><Camera className="h-4 w-4" aria-hidden /> Photo</> },
        ]}
      />
      {tab === "menu" ? (
        <>
          <DishPicker catalog={catalog} selectedDish={selectedDish} onSelect={onSelectDish} />
          <Button size="lg" className="w-full sm:w-auto" onClick={onCheckDish} disabled={checking}>
            {checking && <Loader2 className="h-5 w-5 animate-spin" aria-hidden />}
            Check {pretty(selectedDish)} against this profile
          </Button>
        </>
      ) : (
        <PhotoPicker onPhoto={onPhoto} busy={photoBusy} status={photoStatus} preview={preview} />
      )}
      <p className="flex flex-wrap items-center gap-2 text-[13px] text-ink/55">
        <Badge tone="pine">CNN</Badge> recognises 25 dishes
        <span aria-hidden>→</span>
        <Badge tone="terra">Facts</Badge> enter the knowledge base
        <span aria-hidden>→</span>
        <Badge tone="amber">25 rules</Badge> derive the verdict with a proof
      </p>
    </div>
  );
}
