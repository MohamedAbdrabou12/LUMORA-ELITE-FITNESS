/**
 * Form fields with built-in accessibility: every control has a <label>, hints and errors are
 * linked via aria-describedby, and invalid controls set aria-invalid.
 */
import {
  type InputHTMLAttributes,
  type ReactNode,
  type SelectHTMLAttributes,
  type TextareaHTMLAttributes,
  forwardRef,
  useId,
} from "react";

import { cn } from "./cn";

const CONTROL =
  "w-full rounded-[var(--radius-control)] border bg-surface px-3.5 text-fg placeholder:text-fg-subtle " +
  "transition-colors duration-150 focus:border-accent-text focus:outline-none aria-[invalid=true]:border-danger";

interface FieldProps {
  label: string;
  hint?: string;
  error?: string;
  required?: boolean;
  className?: string;
}

function useFieldIds(error?: string, hint?: string) {
  const id = useId();
  const hintId = hint ? `${id}-hint` : undefined;
  const errorId = error ? `${id}-error` : undefined;
  return {
    id,
    hintId,
    errorId,
    describedBy: [errorId, hintId].filter(Boolean).join(" ") || undefined,
  };
}

function FieldShell({
  id,
  label,
  hint,
  hintId,
  error,
  errorId,
  required,
  className,
  children,
}: FieldProps & { id: string; hintId?: string; errorId?: string; children: ReactNode }) {
  return (
    <div className={cn("flex flex-col gap-1.5", className)}>
      <label htmlFor={id} className="text-sm font-medium text-fg">
        {label}
        {required ? (
          <span className="text-fg-subtle" aria-hidden="true">
            {" "}
            *
          </span>
        ) : null}
      </label>
      {children}
      {hint ? (
        <p id={hintId} className="text-xs text-fg-subtle">
          {hint}
        </p>
      ) : null}
      {error ? (
        <p id={errorId} role="alert" className="text-sm text-danger">
          {error}
        </p>
      ) : null}
    </div>
  );
}

export const TextField = forwardRef<
  HTMLInputElement,
  FieldProps & Omit<InputHTMLAttributes<HTMLInputElement>, "className">
>(function TextField({ label, hint, error, required, className, ...rest }, ref) {
  const ids = useFieldIds(error, hint);
  return (
    <FieldShell {...{ label, hint, error, required, className }} {...ids}>
      <input
        ref={ref}
        id={ids.id}
        aria-invalid={error ? true : undefined}
        aria-describedby={ids.describedBy}
        required={required}
        className={cn(CONTROL, "h-11", error ? "border-danger" : "border-border")}
        {...rest}
      />
    </FieldShell>
  );
});

export const TextAreaField = forwardRef<
  HTMLTextAreaElement,
  FieldProps & Omit<TextareaHTMLAttributes<HTMLTextAreaElement>, "className">
>(function TextAreaField({ label, hint, error, required, className, ...rest }, ref) {
  const ids = useFieldIds(error, hint);
  return (
    <FieldShell {...{ label, hint, error, required, className }} {...ids}>
      <textarea
        ref={ref}
        id={ids.id}
        aria-invalid={error ? true : undefined}
        aria-describedby={ids.describedBy}
        required={required}
        className={cn(CONTROL, "min-h-28 py-2.5", error ? "border-danger" : "border-border")}
        {...rest}
      />
    </FieldShell>
  );
});

export const SelectField = forwardRef<
  HTMLSelectElement,
  FieldProps &
    Omit<SelectHTMLAttributes<HTMLSelectElement>, "className"> & {
      options: ReadonlyArray<{ value: string; label: string }>;
      placeholder?: string;
    }
>(function SelectField(
  { label, hint, error, required, className, options, placeholder, ...rest },
  ref,
) {
  const ids = useFieldIds(error, hint);
  return (
    <FieldShell {...{ label, hint, error, required, className }} {...ids}>
      <select
        ref={ref}
        id={ids.id}
        aria-invalid={error ? true : undefined}
        aria-describedby={ids.describedBy}
        required={required}
        className={cn(CONTROL, "h-11", error ? "border-danger" : "border-border")}
        {...rest}
      >
        {placeholder ? <option value="">{placeholder}</option> : null}
        {options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.label}
          </option>
        ))}
      </select>
    </FieldShell>
  );
});

export const CheckboxField = forwardRef<
  HTMLInputElement,
  { label: ReactNode; hint?: string; className?: string } & Omit<
    InputHTMLAttributes<HTMLInputElement>,
    "type" | "className"
  >
>(function CheckboxField({ label, hint, className, ...rest }, ref) {
  const id = useId();
  return (
    <div className={cn("flex items-start gap-3", className)}>
      <input
        ref={ref}
        id={id}
        type="checkbox"
        aria-describedby={hint ? `${id}-hint` : undefined}
        className="mt-0.5 size-5 shrink-0 cursor-pointer rounded border-border accent-[var(--lumora-accent)]"
        {...rest}
      />
      <div>
        <label htmlFor={id} className="cursor-pointer text-sm text-fg">
          {label}
        </label>
        {hint ? (
          <p id={`${id}-hint`} className="text-xs text-fg-subtle">
            {hint}
          </p>
        ) : null}
      </div>
    </div>
  );
});
