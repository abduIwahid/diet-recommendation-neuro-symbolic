import * as React from "react";
import { cn } from "@/lib/utils";

const tones = {
  pine: "bg-pine/10 text-pine-deep ring-pine/20",
  terra: "bg-terra/12 text-terra-deep ring-terra/25",
  amber: "bg-amber-soft text-amber-deep ring-amber-deep/25",
  green: "bg-leaf/15 text-leaf-deep ring-leaf/30",
  red: "bg-clay/12 text-clay-deep ring-clay/30",
  neutral: "bg-ink/6 text-ink/75 ring-ink/12",
} as const;

export function Badge({
  className, tone = "neutral", ...props
}: React.HTMLAttributes<HTMLSpanElement> & { tone?: keyof typeof tones }) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-semibold ring-1 ring-inset",
        tones[tone], className,
      )}
      {...props}
    />
  );
}
