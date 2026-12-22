import * as React from "react";
import { ChevronDown } from "lucide-react";
import { cn } from "@/lib/utils";
import { pretty } from "@/lib/utils";

/** Native select styled as a shadcn trigger: reliable on phones, keyboard
 *  friendly, and large enough to tap. */
export function Select({
  className, options, ...props
}: React.SelectHTMLAttributes<HTMLSelectElement> & { options: string[] }) {
  return (
    <div className="relative">
      <select
        className={cn(
          "min-h-11 w-full appearance-none rounded-2xl border border-ink/12 bg-white/85",
          "pr-10 pl-4 text-sm font-medium text-ink",
          "transition focus:border-pine/50 focus:outline-none focus:ring-4 focus:ring-pine/12",
          className,
        )}
        {...props}
      >
        {options.map((opt) => (
          <option key={opt} value={opt}>{pretty(opt)}</option>
        ))}
      </select>
      <ChevronDown
        className="pointer-events-none absolute top-1/2 right-3 h-4 w-4 -translate-y-1/2 text-ink/45"
        aria-hidden
      />
    </div>
  );
}
