import { cn } from "@/lib/utils";

export function Skeleton({ className }: { className?: string }) {
  return (
    <div
      aria-hidden
      className={cn(
        "animate-pulse rounded-2xl bg-gradient-to-r from-ink/8 via-ink/12 to-ink/8",
        className,
      )}
    />
  );
}
