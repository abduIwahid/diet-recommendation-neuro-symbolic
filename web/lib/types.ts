export interface Nutrition {
  calories_kcal?: number;
  protein_g?: number;
  carbs_g?: number;
  fat_g?: number;
  sugar_g?: number;
  sodium_mg?: number;
  fibre_g?: number;
}

export interface Dish {
  id: string;
  name: string;
  cuisine: string;
  course: string;
  ingredients: string[];
  nutrition: Nutrition;
  spicy_level: number | null;
}

export interface DemoProfile {
  id: string;
  name: string;
  diet: string;
  goal: string;
  conditions: string[];
  allergy: string;
  bmi: number;
  age: number;
  dislikes: string | null;
}

export interface CustomProfile {
  diet: string;
  goal: string;
  conditions: string[];
  allergy: string;
  bmi: number;
}

export interface RuleInfo {
  id: string;
  name: string;
  description: string;
  clauses: number;
}

export interface Stats {
  facts: number;
  rules: number;
  dishes: number;
  cnn_classes: number;
  cnn_accuracy: number;
  tests_passing: number;
  confidence_threshold: number;
}

export interface Prediction {
  label: string;
  confidence: number;
}

export interface VerdictPackage {
  dish: string | null;
  user: string;
  verdict: "recommended" | "avoid" | null;
  verdict_label: "recommended" | "avoid" | "uncertain";
  explanation: string;
  cautions: string[];
  portion_advice: string[];
  alternatives: string[];
  alternatives_kind: string;
  meal_candidates: { high: string[]; ok: string[] };
  calories: number | null;
  mode: string;
  predictions: Prediction[];
  confidence: number | null;
  matched: boolean | null;
  uncertain: boolean | null;
  dish_detail: Dish | null;
  daily_pick?: boolean;
}

export type ProfileSelection =
  | { kind: "demo"; demo_user: string }
  | { kind: "custom"; custom_profile: CustomProfile };

export function profileBody(sel: ProfileSelection) {
  return sel.kind === "demo"
    ? { demo_user: sel.demo_user }
    : { custom_profile: sel.custom_profile };
}
