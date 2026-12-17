import type { ComponentProps } from "react";

import { cn } from "cn";

function Skeleton({ className, ...props }: ComponentProps<"div">) {
  return (
    <div
      aria-hidden="true"
      className={cn(
        "relative overflow-hidden rounded-md bg-muted after:absolute after:inset-0 after:-translate-x-full after:bg-gradient-to-r after:from-transparent after:via-background/70 after:to-transparent after:animate-[shimmer_1.5s_ease-in-out_infinite] motion-reduce:after:animate-none",
        className,
      )}
      {...props}
    />
  );
}

export { Skeleton };
