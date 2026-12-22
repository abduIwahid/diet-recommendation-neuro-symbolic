import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function pretty(atom: string): string {
  return atom.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}
