import * as React from "react";
import { cn } from "@/lib/utils";

type Variant = "primary" | "accent" | "outline" | "ghost";
type Size = "sm" | "md" | "lg";

const variants: Record<Variant, string> = {
  primary:
    "bg-pine text-cream shadow-[0_10px_24px_-10px_rgba(20,61,43,0.55)] hover:bg-pine-deep hover:-translate-y-0.5 active:translate-y-0",
  accent:
    "bg-terra text-white shadow-[0_10px_24px_-10px_rgba(194,94,46,0.6)] hover:bg-terra-deep hover:-translate-y-0.5 active:translate-y-0",
  outline:
    "border border-pine/25 bg-white/60 text-pine hover:border-pine/50 hover:bg-white",
  ghost: "text-pine hover:bg-pine/8",
};
const sizes: Record<Size, string> = {
  sm: "min-h-11 px-4 text-sm",
  md: "min-h-11 px-5 text-sm",
  lg: "min-h-12 px-7 text-base",
};

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
}

export const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "primary", size = "md", type = "button", ...props }, ref) => (
    <button
      ref={ref}
      type={type}
      className={cn(
        "inline-flex items-center justify-center gap-2 rounded-full font-semibold",
        "transition-all duration-200 focus-visible:outline-2 focus-visible:outline-offset-2",
        "focus-visible:outline-terra disabled:pointer-events-none disabled:opacity-50",
        variants[variant], sizes[size], className,
      )}
      {...props}
    />
  ),
);
Button.displayName = "Button";
