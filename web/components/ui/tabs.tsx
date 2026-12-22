"use client";

import * as React from "react";
import { motion } from "motion/react";
import { cn } from "@/lib/utils";

export interface TabItem {
  value: string;
  label: React.ReactNode;
}

export function Tabs({
  value, onValueChange, items, className, layoutId = "tab-pill",
}: {
  value: string;
  onValueChange: (value: string) => void;
  items: TabItem[];
  className?: string;
  layoutId?: string;
}) {
  return (
    <div
      role="tablist"
      className={cn(
        "inline-flex flex-wrap gap-1 rounded-full bg-pine/8 p-1 ring-1 ring-pine/10",
        className,
      )}
    >
      {items.map((item) => {
        const active = item.value === value;
        return (
          <button
            key={item.value}
            role="tab"
            aria-selected={active}
            onClick={() => onValueChange(item.value)}
            className={cn(
              "relative min-h-11 rounded-full px-4 text-sm font-semibold transition-colors",
              "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-terra",
              active ? "text-cream" : "text-pine hover:bg-pine/8",
            )}
          >
            {active && (
              <motion.span
                layoutId={layoutId}
                className="absolute inset-0 rounded-full bg-pine shadow-md"
                transition={{ type: "spring", stiffness: 420, damping: 34 }}
              />
            )}
            <span className="relative z-10 inline-flex items-center gap-2">{item.label}</span>
          </button>
        );
      })}
    </div>
  );
}
