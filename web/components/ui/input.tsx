import * as React from "react";
import { cn } from "@/lib/utils";

export const Input = React.forwardRef<HTMLInputElement, React.InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={cn(
        "min-h-11 w-full rounded-2xl border border-ink/12 bg-white/85 px-4 text-sm text-ink",
        "placeholder:text-ink/40 shadow-[inset_0_1px_2px_rgba(58,42,20,0.05)]",
        "transition focus:border-pine/50 focus:outline-none focus:ring-4 focus:ring-pine/12",
        className,
      )}
      {...props}
    />
  ),
);
Input.displayName = "Input";

export function Label({ className, ...props }: React.LabelHTMLAttributes<HTMLLabelElement>) {
  return (
    <label
      className={cn("text-xs font-bold tracking-wide text-ink/60 uppercase", className)}
      {...props}
    />
  );
}
