/**
 * Multi-step booking request (FR-LEAD-01..11). No account needed. Validation mirrors the
 * backend (schema.ts); the server re-validates and its field errors are mapped back here.
 */
import { zodResolver } from "@hookform/resolvers/zod";
import { useMemo, useState } from "react";
import { type FieldPath, useForm, useWatch } from "react-hook-form";
import { useSearchParams } from "react-router";

import { Button, ButtonAnchor } from "~/components/ui/Button";
import { CheckboxField, SelectField, TextAreaField, TextField } from "~/components/ui/Field";
import { Card } from "~/components/ui/Layout";
import { cn } from "~/components/ui/cn";
import { whatsappLink } from "~/content/site";
import { readAttribution } from "~/features/attribution/attribution";
import { usePackages } from "~/features/packages/usePackages";
import { useT } from "~/i18n";
import { ApiError } from "~/services/api";
import { type BookingCreated, bookingsApi } from "~/services/endpoints";

import {
  type BookingForm as FormInput,
  type BookingValues,
  DAYS,
  EMIRATES,
  FITNESS_GOALS,
  LOCATION_TYPES,
  TIME_WINDOWS,
  bookingSchema,
  toBookingPayload,
} from "./schema";

const STEP_FIELDS: FieldPath<FormInput>[][] = [
  ["full_name", "email", "phone", "emirate", "area"],
  ["location_type", "fitness_goal", "package_code", "preferred_schedule"],
  ["notes", "marketing_consent"],
];

const EMIRATE_LABELS: Record<(typeof EMIRATES)[number], { en: string; ar: string }> = {
  dubai: { en: "Dubai", ar: "دبي" },
  abu_dhabi: { en: "Abu Dhabi", ar: "أبوظبي" },
  sharjah: { en: "Sharjah", ar: "الشارقة" },
  ajman: { en: "Ajman", ar: "عجمان" },
  ras_al_khaimah: { en: "Ras Al Khaimah", ar: "رأس الخيمة" },
  fujairah: { en: "Fujairah", ar: "الفجيرة" },
  umm_al_quwain: { en: "Umm Al Quwain", ar: "أم القيوين" },
};

function newIdempotencyKey(): string {
  return (
    globalThis.crypto?.randomUUID?.() ?? `${Date.now()}-${Math.random().toString(36).slice(2)}`
  );
}

export function BookingForm() {
  const { t, locale, fmt } = useT();
  const b = t.booking;
  const [params] = useSearchParams();
  const packages = usePackages();
  const [step, setStep] = useState(0);
  const [done, setDone] = useState<BookingCreated | null>(null);
  const [formError, setFormError] = useState<string | null>(null);
  // Lazy initializers: computed once per form session (no impure calls during render).
  const [startedAt, setStartedAt] = useState(() => Date.now());
  // Stable for this form session so retries after a network error never duplicate.
  const [idempotencyKey, setIdempotencyKey] = useState(newIdempotencyKey);

  const requested = params.get("package");
  const defaults = useMemo<Partial<FormInput>>(
    () => ({
      country: "AE",
      location_type: "undecided",
      package_code: requested && /^[a-z0-9-]{1,32}$/.test(requested) ? requested : undefined,
      preferred_schedule: { days: [], time_windows: [] },
      marketing_consent: { email: false, whatsapp: false, phone: false },
      website: "",
    }),
    [requested],
  );

  const form = useForm<FormInput, unknown, BookingValues>({
    resolver: zodResolver(bookingSchema),
    defaultValues: defaults,
    mode: "onTouched",
  });
  const { register, handleSubmit, trigger, formState, setError, reset, control } = form;
  const values = useWatch({ control });
  const errors = formState.errors;
  const err = (msg?: string) => msg;

  async function goNext() {
    setFormError(null);
    if (await trigger(STEP_FIELDS[step], { shouldFocus: true })) setStep((s) => s + 1);
  }

  const onSubmit = handleSubmit(async (values) => {
    setFormError(null);
    try {
      const payload = toBookingPayload(values, startedAt, readAttribution());
      setDone(await bookingsApi.create(payload, idempotencyKey));
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch (e) {
      if (e instanceof ApiError && e.code === "VALIDATION_ERROR" && e.details.length) {
        let firstStep = 2;
        for (const d of e.details) {
          const field = d.field.split(".")[0] as FieldPath<FormInput>;
          setError(field, { message: d.message });
          const idx = STEP_FIELDS.findIndex((fs) => fs.includes(field));
          if (idx >= 0) firstStep = Math.min(firstStep, idx);
        }
        setStep(firstStep);
        setFormError(b.errorFields);
      } else if (e instanceof ApiError && e.code === "RATE_LIMITED") {
        setFormError(b.errorRateLimited);
      } else {
        setFormError(b.errorGeneric);
      }
    }
  });

  if (done) {
    return (
      <Card
        highlighted
        role="status"
        aria-live="polite"
        className="flex flex-col items-start gap-5"
      >
        <h2 className="font-display text-4xl uppercase">{b.successTitle}</h2>
        <p className="text-fg-muted">{fmt(b.successBody, { ref: done.reference })}</p>
        <p className="font-display text-3xl tracking-wider text-accent-text" dir="ltr">
          {done.reference}
        </p>
        <div className="flex flex-wrap gap-3">
          <ButtonAnchor href={whatsappLink(`Booking ${done.reference}`)}>
            {b.successWhatsapp}
          </ButtonAnchor>
          <Button
            variant="secondary"
            onClick={() => {
              reset(defaults);
              setIdempotencyKey(newIdempotencyKey());
              setStartedAt(Date.now());
              setDone(null);
              setStep(0);
            }}
          >
            {b.another}
          </Button>
        </div>
      </Card>
    );
  }

  const pkgName = packages.data?.find((p) => p.code === values.package_code)?.name;

  return (
    <form onSubmit={onSubmit} noValidate aria-describedby={formError ? "booking-error" : undefined}>
      <ol
        className="mb-8 grid grid-cols-3 gap-2"
        aria-label={fmt(b.stepOf, { n: step + 1, total: 3 })}
      >
        {b.steps.map((label, i) => (
          <li
            key={label}
            aria-current={i === step ? "step" : undefined}
            className={cn(
              "border-t-2 pt-2 text-xs font-semibold sm:text-sm",
              i <= step ? "border-accent text-fg" : "border-border text-fg-subtle",
            )}
          >
            <span className="block text-fg-subtle">{i + 1}</span>
            {label}
          </li>
        ))}
      </ol>

      {/* Honeypot: hidden from people and assistive tech; bots tend to fill it. */}
      <div aria-hidden="true" className="absolute -start-[9999px] h-px w-px overflow-hidden">
        <label htmlFor="website">Website</label>
        <input id="website" tabIndex={-1} autoComplete="off" {...register("website")} />
      </div>

      {formError ? (
        <p
          id="booking-error"
          role="alert"
          className="mb-6 rounded-md border border-danger/60 p-3 text-sm text-danger"
        >
          {formError}
        </p>
      ) : null}

      <div hidden={step !== 0} className="grid gap-5 sm:grid-cols-2">
        <TextField
          label={b.fullName}
          required
          autoComplete="name"
          error={err(errors.full_name?.message)}
          {...register("full_name")}
        />
        <TextField
          label={b.email}
          type="email"
          required
          autoComplete="email"
          error={err(errors.email?.message)}
          {...register("email")}
        />
        <TextField
          label={b.phone}
          type="tel"
          required
          autoComplete="tel"
          dir="ltr"
          hint={b.phoneHint}
          error={err(errors.phone?.message)}
          {...register("phone")}
        />
        <SelectField
          label={b.emirate}
          required
          placeholder={b.select}
          options={EMIRATES.map((e) => ({ value: e, label: EMIRATE_LABELS[e][locale] }))}
          error={err(errors.emirate?.message)}
          {...register("emirate", { setValueAs: (v: string) => v || undefined })}
        />
        <TextField
          label={b.area}
          hint={b.areaHint}
          autoComplete="address-level2"
          error={err(errors.area?.message)}
          className="sm:col-span-2"
          {...register("area")}
        />
      </div>

      <div hidden={step !== 1} className="flex flex-col gap-6">
        <fieldset>
          <legend className="mb-3 text-sm font-medium">{b.location}</legend>
          <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">
            {LOCATION_TYPES.map((l) => (
              <ChoiceCard
                key={l}
                type="radio"
                value={l}
                label={b.locations[l]}
                {...register("location_type")}
              />
            ))}
          </div>
        </fieldset>
        <SelectField
          label={b.goal}
          required
          placeholder={b.select}
          options={FITNESS_GOALS.map((g) => ({ value: g, label: b.goals[g] }))}
          error={err(errors.fitness_goal?.message)}
          {...register("fitness_goal", { setValueAs: (v: string) => v || undefined })}
        />
        <fieldset>
          <legend className="mb-3 text-sm font-medium">{b.package}</legend>
          <div className="grid gap-2 sm:grid-cols-4">
            {(packages.data ?? []).map((p) => (
              <ChoiceCard
                key={p.code}
                type="radio"
                value={p.code}
                label={p.name}
                sub={`${p.price.formatted} · ${p.sessions} ${t.common.sessions}`}
                {...register("package_code", { setValueAs: (v: string) => v || undefined })}
              />
            ))}
            <ChoiceCard
              type="radio"
              value=""
              label={b.noPackage}
              {...register("package_code", { setValueAs: (v: string) => v || undefined })}
            />
          </div>
        </fieldset>
        <fieldset>
          <legend className="mb-3 text-sm font-medium">{b.days}</legend>
          <div className="flex flex-wrap gap-2">
            {DAYS.map((d) => (
              <ChoiceCard
                key={d}
                compact
                type="checkbox"
                value={d}
                label={b.dayNames[d]}
                {...register("preferred_schedule.days")}
              />
            ))}
          </div>
        </fieldset>
        <fieldset>
          <legend className="mb-3 text-sm font-medium">{b.times}</legend>
          <div className="flex flex-wrap gap-2">
            {TIME_WINDOWS.map((w) => (
              <ChoiceCard
                key={w}
                compact
                type="checkbox"
                value={w}
                label={b.timeNames[w]}
                {...register("preferred_schedule.time_windows")}
              />
            ))}
          </div>
        </fieldset>
      </div>

      <div hidden={step !== 2} className="flex flex-col gap-6">
        <TextAreaField
          label={b.notes}
          hint={b.notesHint}
          maxLength={1000}
          error={err(errors.notes?.message)}
          {...register("notes")}
        />
        <fieldset className="rounded-[var(--radius-card)] border border-border p-5">
          <legend className="px-1 text-sm font-semibold">{b.consentTitle}</legend>
          <p className="mb-4 text-xs text-fg-subtle">{b.consentBody}</p>
          <div className="flex flex-col gap-3">
            <CheckboxField label={b.consentWhatsapp} {...register("marketing_consent.whatsapp")} />
            <CheckboxField label={b.consentEmail} {...register("marketing_consent.email")} />
            <CheckboxField label={b.consentPhone} {...register("marketing_consent.phone")} />
          </div>
        </fieldset>
        <Card className="text-sm">
          <h3 className="mb-3 font-semibold">{b.summary}</h3>
          <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-2 text-fg-muted">
            <dt>{b.fullName}</dt>
            <dd className="text-fg">{values.full_name}</dd>
            <dt>{b.phone}</dt>
            <dd className="text-fg" dir="ltr">
              {values.phone}
            </dd>
            <dt>{b.package}</dt>
            <dd className="text-fg">{pkgName ?? b.noPackage}</dd>
            <dt>{b.goal}</dt>
            <dd className="text-fg">{values.fitness_goal ? b.goals[values.fitness_goal] : "-"}</dd>
          </dl>
        </Card>
        <p className="text-xs text-fg-subtle">{b.privacyNote}</p>
      </div>

      <div className="mt-8 flex flex-wrap justify-between gap-3">
        {step > 0 ? (
          <Button variant="secondary" onClick={() => setStep((s) => s - 1)}>
            {b.back}
          </Button>
        ) : (
          <span />
        )}
        {step < 2 ? (
          <Button key="next" type="button" onClick={goNext}>
            {b.next}
          </Button>
        ) : (
          <Button key="submit" type="submit" loading={formState.isSubmitting}>
            {formState.isSubmitting ? b.sending : b.submit}
          </Button>
        )}
      </div>
    </form>
  );
}

type ChoiceProps = React.InputHTMLAttributes<HTMLInputElement> & {
  label: string;
  sub?: string;
  compact?: boolean;
};

function ChoiceCard({
  label,
  sub,
  compact,
  className,
  ref,
  ...input
}: ChoiceProps & { ref?: React.Ref<HTMLInputElement> }) {
  return (
    <label
      className={cn(
        "flex cursor-pointer flex-col rounded-[var(--radius-control)] border border-border bg-surface text-sm transition-colors",
        "has-[:checked]:border-accent-text has-[:checked]:bg-accent/10 has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-accent-text",
        compact ? "px-3 py-2" : "px-4 py-3",
        className,
      )}
    >
      <input ref={ref} className="sr-only" {...input} />
      <span className="font-medium text-fg">{label}</span>
      {sub ? <span className="mt-0.5 text-xs text-fg-muted">{sub}</span> : null}
    </label>
  );
}
