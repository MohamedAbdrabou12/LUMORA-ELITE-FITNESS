/**
 * Public contact form. No account needed. Validation mirrors the backend (schema.ts);
 * the server re-validates and its field errors are shown on the matching fields.
 */
import { zodResolver } from "@hookform/resolvers/zod";
import { useState } from "react";
import { type FieldPath, useForm } from "react-hook-form";

import { Button, ButtonAnchor } from "~/components/ui/Button";
import { CheckboxField, TextAreaField, TextField } from "~/components/ui/Field";
import { Card } from "~/components/ui/Layout";
import { whatsappLink } from "~/content/site";
import { readAttribution } from "~/features/attribution/attribution";
import { useT } from "~/i18n";
import { ApiError } from "~/services/api";
import { contactApi } from "~/services/endpoints";

import {
  type ContactForm as FormInput,
  type ContactValues,
  contactSchema,
  toContactPayload,
} from "./schema";

const DEFAULTS: FormInput = {
  full_name: "",
  email: "",
  phone: "",
  message: "",
  marketing_consent: { email: false, whatsapp: false, phone: false },
  website: "",
};

export function ContactForm() {
  const { t } = useT();
  const c = t.contact;
  const b = t.booking;
  const [sent, setSent] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);
  const [startedAt, setStartedAt] = useState(() => Date.now());

  const { register, handleSubmit, formState, setError, reset } = useForm<
    FormInput,
    unknown,
    ContactValues
  >({
    resolver: zodResolver(contactSchema),
    defaultValues: DEFAULTS,
    // Validate on submit, then live: errors appearing on blur would shift the button mid-click.
    mode: "onSubmit",
    reValidateMode: "onChange",
  });
  const errors = formState.errors;

  const onSubmit = handleSubmit(async (values) => {
    setFormError(null);
    try {
      await contactApi.send(toContactPayload(values, startedAt, readAttribution()));
      setSent(true);
    } catch (e) {
      if (e instanceof ApiError && e.code === "VALIDATION_ERROR" && e.details.length) {
        for (const d of e.details) {
          setError(d.field.split(".")[0] as FieldPath<FormInput>, { message: d.message });
        }
        setFormError(b.errorFields);
      } else if (e instanceof ApiError && e.code === "RATE_LIMITED") {
        setFormError(c.errorRateLimited);
      } else {
        setFormError(b.errorGeneric);
      }
    }
  });

  if (sent) {
    return (
      <Card
        highlighted
        role="status"
        aria-live="polite"
        className="flex flex-col items-start gap-5"
      >
        <h3 className="font-display text-3xl uppercase">{c.successTitle}</h3>
        <p className="text-fg-muted">{c.successBody}</p>
        <div className="flex flex-wrap gap-3">
          <ButtonAnchor href={whatsappLink()}>{t.common.whatsapp}</ButtonAnchor>
          <Button
            variant="secondary"
            onClick={() => {
              reset(DEFAULTS);
              setStartedAt(Date.now());
              setSent(false);
            }}
          >
            {c.another}
          </Button>
        </div>
      </Card>
    );
  }

  return (
    <form
      onSubmit={onSubmit}
      noValidate
      aria-describedby={formError ? "contact-error" : undefined}
      className="relative flex flex-col gap-5"
    >
      {/* Honeypot: hidden from people and assistive tech; bots tend to fill it. */}
      <div aria-hidden="true" className="absolute -start-[9999px] h-px w-px overflow-hidden">
        <label htmlFor="contact-website">Website</label>
        <input id="contact-website" tabIndex={-1} autoComplete="off" {...register("website")} />
      </div>

      {formError ? (
        <p
          id="contact-error"
          role="alert"
          className="rounded-md border border-danger/60 p-3 text-sm text-danger"
        >
          {formError}
        </p>
      ) : null}

      <div className="grid gap-5 sm:grid-cols-2">
        <TextField
          label={b.fullName}
          required
          autoComplete="name"
          error={errors.full_name?.message}
          className="sm:col-span-2"
          {...register("full_name")}
        />
        <TextField
          label={b.email}
          type="email"
          required
          autoComplete="email"
          error={errors.email?.message}
          {...register("email")}
        />
        <TextField
          label={b.phone}
          type="tel"
          required
          autoComplete="tel"
          dir="ltr"
          hint={b.phoneHint}
          error={errors.phone?.message}
          {...register("phone")}
        />
      </div>
      <TextAreaField
        label={c.message}
        required
        hint={c.messageHint}
        maxLength={2000}
        error={errors.message?.message}
        {...register("message")}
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
      <p className="text-xs text-fg-subtle">{b.privacyNote}</p>
      <div>
        <Button type="submit" loading={formState.isSubmitting}>
          {formState.isSubmitting ? c.sending : c.send}
        </Button>
      </div>
    </form>
  );
}
