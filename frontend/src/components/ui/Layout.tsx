import type { HTMLAttributes, ReactNode } from "react";

import { cn } from "./cn";

export function Container({ className, ...rest }: HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cn("mx-auto w-full max-w-7xl px-4 sm:px-6 lg:px-8", className)} {...rest} />
  );
}

export function Section({
  className,
  children,
  ...rest
}: HTMLAttributes<HTMLElement> & { children: ReactNode }) {
  return (
    <section className={cn("py-16 sm:py-24", className)} {...rest}>
      <Container>{children}</Container>
    </section>
  );
}

/** Small label above a heading, e.g. "Membership Plans" in the reference. */
export function Eyebrow({ className, ...rest }: HTMLAttributes<HTMLParagraphElement>) {
  return (
    <p
      className={cn(
        "inline-flex w-fit items-center rounded-md border border-border px-2.5 py-1 text-xs font-semibold tracking-wide text-accent-text",
        className,
      )}
      {...rest}
    />
  );
}

export function DisplayHeading({
  as: Tag = "h2",
  className,
  ...rest
}: HTMLAttributes<HTMLHeadingElement> & { as?: "h1" | "h2" | "h3" }) {
  return (
    <Tag
      className={cn(
        "font-display uppercase leading-[0.95] tracking-tight text-fg",
        Tag === "h1" ? "text-5xl sm:text-6xl lg:text-7xl" : "text-4xl sm:text-5xl",
        className,
      )}
      {...rest}
    />
  );
}

export function Lead({ className, ...rest }: HTMLAttributes<HTMLParagraphElement>) {
  return (
    <p
      className={cn("max-w-2xl text-base leading-relaxed text-fg-muted sm:text-lg", className)}
      {...rest}
    />
  );
}

export function Card({
  className,
  highlighted,
  ...rest
}: HTMLAttributes<HTMLDivElement> & { highlighted?: boolean }) {
  return (
    <div
      className={cn(
        "rounded-[var(--radius-card)] border bg-surface p-6 shadow-[var(--lumora-shadow-card)] sm:p-8",
        highlighted ? "border-accent" : "border-border",
        className,
      )}
      {...rest}
    />
  );
}

export function Badge({
  className,
  tone = "accent",
  ...rest
}: HTMLAttributes<HTMLSpanElement> & { tone?: "accent" | "neutral" | "warning" }) {
  const tones = {
    accent: "border-accent text-accent-text bg-bg",
    neutral: "border-border text-fg-muted bg-surface",
    warning: "border-danger/60 text-danger bg-bg",
  } as const;
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-md border px-2.5 py-1 text-xs font-semibold",
        tones[tone],
        className,
      )}
      {...rest}
    />
  );
}

export function Skeleton({ className }: { className?: string }) {
  return (
    <div
      aria-hidden="true"
      className={cn("animate-pulse rounded-md bg-surface-strong", className)}
    />
  );
}

/** Visually hidden but available to screen readers. */
export function VisuallyHidden({ children }: { children: ReactNode }) {
  return <span className="sr-only">{children}</span>;
}
