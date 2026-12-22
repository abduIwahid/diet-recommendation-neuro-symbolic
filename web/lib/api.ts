import fallback from "./fallback.json";
import type {
  Dish, DemoProfile, Prediction, ProfileSelection, RuleInfo, Stats,
  VerdictPackage,
} from "./types";
import { profileBody } from "./types";

export const API_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

export interface Catalog {
  dishes: Dish[];
  demoUsers: DemoProfile[];
  options: { diets: string[]; goals: string[]; conditions: string[]; allergies: string[] };
  rules: RuleInfo[];
  stats: Stats;
  source: "live" | "cached";
}

export const cachedCatalog: Catalog = {
  dishes: fallback.dishes as Dish[],
  demoUsers: fallback.demo_users as DemoProfile[],
  options: fallback.options,
  rules: fallback.rules as RuleInfo[],
  stats: fallback.stats as Stats,
  source: "cached",
};

async function getJson<T>(path: string, timeoutMs = 6000): Promise<T> {
  const ctrl = new AbortController();
  const timer = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(`${API_URL}${path}`, { signal: ctrl.signal });
    if (!res.ok) throw new Error(`API ${path} returned ${res.status}`);
    return (await res.json()) as T;
  } finally {
    clearTimeout(timer);
  }
}

/** Load menu/profiles/rules/stats from the API; fall back to the generated
 *  snapshot of the same KB (labelled cached) when the API is unreachable. */
export async function loadCatalog(): Promise<Catalog> {
  try {
    const [dishes, profiles, rules, stats] = await Promise.all([
      getJson<{ dishes: Dish[] }>("/dishes"),
      getJson<{ demo_users: DemoProfile[]; options: Catalog["options"] }>("/profiles"),
      getJson<{ rules: RuleInfo[] }>("/rules"),
      getJson<Stats>("/stats"),
    ]);
    return {
      dishes: dishes.dishes,
      demoUsers: profiles.demo_users,
      options: profiles.options,
      rules: rules.rules,
      stats,
      source: "live",
    };
  } catch {
    return cachedCatalog;
  }
}

async function postJson<T>(path: string, body: unknown): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  } catch {
    throw new Error(
      "The reasoning API is unreachable, so no verdict can be derived. " +
      "Start the backend and retry. Verdicts are never faked in the browser.");
  }
  if (!res.ok) {
    let detail = `API returned ${res.status}`;
    try {
      const data = await res.json();
      if (data?.detail) detail = String(data.detail);
    } catch { /* keep default */ }
    throw new Error(detail);
  }
  return (await res.json()) as T;
}

export function analyseDish(dish: string, sel: ProfileSelection) {
  return postJson<VerdictPackage>("/analyse/dish", { dish, ...profileBody(sel) });
}

export function analysePredictions(predictions: Prediction[], sel: ProfileSelection) {
  return postJson<VerdictPackage>("/analyse/predictions", {
    predictions: predictions.map((p) => [p.label, p.confidence]),
    ...profileBody(sel),
  });
}
