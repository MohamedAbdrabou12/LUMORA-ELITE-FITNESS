import type { AnchorHTMLAttributes, ButtonHTMLAttributes, ReactNode } from "react";
import { Link, type LinkProps } from "react-router";

import { cn } from "./cn";

export type ButtonVariant = "primary" | "secondary" | "outline" | "ghost";
export type ButtonSize = "sm" | "md" | "lg";

interface StyleProps {
  variant?: ButtonVariant;
  size?: ButtonSize;
  block?: boolean;
}

const VARIANTS: Record<ButtonVariant, string> = {
  primary:
    "bg-accent text-on-accent border border-accent-edge hover:bg-accent-hover disabled:hover:bg-accent",
  secondary: "bg-surface-strong text-fg border border-border hover:border-fg-subtle",
  outline: "bg-transparent text-fg border border-fg/70 hover:border-fg hover:bg-fg/5",
  ghost: "bg-transparent text-fg border border-transparent hover:bg-fg/5",
};

const SIZES: Record<ButtonSize, string> = {
  sm: "h-9 px-4 text-sm",
  md: "h-11 px-5 text-sm",
  lg: "h-13 px-7 text-base",
};

export function buttonClasses({ variant = "primary", size = "md", block }: StyleProps = {}) {
  return cn(
    "inline-flex shrink-0 items-center justify-center gap-2 whitespace-nowrap rounded-[var(--radius-control)] font-semibold",
    "transition-[background-color,border-color,transform] duration-200 ease-[var(--ease-out-quint)]",
    "active:translate-y-px disabled:cursor-not-allowed disabled:opacity-50",
    VARIANTS[variant],
    SIZES[size],
    block && "w-full",
  );
}

export function Button({
  variant,
  size,
  block,
  className,
  type = "button",
  loading,
  children,
  ...rest
}: ButtonHTMLAttributes<HTMLButtonElement> & StyleProps & { loading?: boolean }) {
  return (
    <button
      type={type}
      className={cn(buttonClasses({ variant, size, block }), className)}
      aria-busy={loading || undefined}
      disabled={rest.disabled || loading}
      {...rest}
    >
      {loading ? <Spinner /> : null}
      {children}
    </button>
  );
}

export function ButtonLink({ variant, size, block, className, ...rest }: LinkProps & StyleProps) {
  return <Link className={cn(buttonClasses({ variant, size, block }), className)} {...rest} />;
}

/** External links (WhatsApp, phone). Opens http(s) links in a new tab safely. */
export function ButtonAnchor({
  variant,
  size,
  block,
  className,
  href,
  children,
  ...rest
}: AnchorHTMLAttributes<HTMLAnchorElement> & StyleProps & { href: string; children: ReactNode }) {
  const external = href.startsWith("http");
  return (
    <a
      href={href}
      className={cn(buttonClasses({ variant, size, block }), className)}
      {...(external ? { target: "_blank", rel: "noopener noreferrer" } : {})}
      {...rest}
    >
      {children}
    </a>
  );
}

function Spinner() {
  return (
    <span
      aria-hidden="true"
      className="size-4 animate-spin rounded-full border-2 border-current border-t-transparent"
    />
  );
}
