/**
 * Internal component gallery for design review and visual QA (not indexed, not linked).
 */
import { Button, ButtonAnchor } from "~/components/ui/Button";
import { CheckboxField, SelectField, TextAreaField, TextField } from "~/components/ui/Field";
import {
  Badge,
  Card,
  Container,
  DisplayHeading,
  Eyebrow,
  Lead,
  Skeleton,
} from "~/components/ui/Layout";
import { whatsappLink } from "~/content/site";

import type { Route } from "./+types/styleguide";

export function meta(): Route.MetaDescriptors {
  return [{ title: "Style guide | Lumora" }, { name: "robots", content: "noindex, nofollow" }];
}

const swatches = [
  ["bg", "bg-bg"],
  ["surface", "bg-surface"],
  ["surface-strong", "bg-surface-strong"],
  ["border", "bg-border"],
  ["accent", "bg-accent"],
  ["accent-text", "bg-accent-text"],
  ["fg", "bg-fg"],
  ["fg-muted", "bg-fg-muted"],
  ["fg-subtle", "bg-fg-subtle"],
] as const;

export default function Styleguide() {
  return (
    <Container className="flex flex-col gap-14 py-14">
      <header className="flex flex-col gap-4">
        <Eyebrow>Design system</Eyebrow>
        <DisplayHeading as="h1">Personal training, at your place</DisplayHeading>
        <Lead>
          Tokens and components for the Lumora website. Toggle the theme in the header to review
          light mode.
        </Lead>
      </header>

      <section aria-labelledby="sg-colours" className="flex flex-col gap-4">
        <h2 id="sg-colours" className="text-lg font-semibold">
          Colour tokens
        </h2>
        <ul className="grid grid-cols-3 gap-3 sm:grid-cols-5 lg:grid-cols-9">
          {swatches.map(([name, cls]) => (
            <li key={name} className="flex flex-col gap-2 text-xs text-fg-muted">
              <span className={`h-16 rounded-lg border border-border ${cls}`} />
              {name}
            </li>
          ))}
        </ul>
      </section>

      <section aria-labelledby="sg-buttons" className="flex flex-col gap-4">
        <h2 id="sg-buttons" className="text-lg font-semibold">
          Buttons
        </h2>
        <div className="flex flex-wrap items-center gap-3">
          <Button>Primary</Button>
          <Button variant="secondary">Secondary</Button>
          <Button variant="outline">Outline</Button>
          <Button variant="ghost">Ghost</Button>
          <Button loading>Saving</Button>
          <Button disabled>Disabled</Button>
          <ButtonAnchor href={whatsappLink()} variant="secondary">
            WhatsApp
          </ButtonAnchor>
        </div>
      </section>

      <section aria-labelledby="sg-cards" className="grid gap-6 md:grid-cols-3">
        <h2 id="sg-cards" className="sr-only">
          Cards
        </h2>
        <Card>
          <p className="text-sm text-fg-muted">Standard card</p>
          <p className="mt-2 font-display text-4xl uppercase">AED 0</p>
          <Skeleton className="mt-4 h-3 w-2/3" />
        </Card>
        <Card highlighted className="relative">
          <Badge className="absolute -top-3 left-1/2 -translate-x-1/2">Most Popular</Badge>
          <p className="text-sm text-fg-muted">Highlighted card</p>
          <p className="mt-2 font-display text-4xl uppercase">AED 0</p>
        </Card>
        <Card>
          <div className="flex flex-wrap gap-2">
            <Badge>Accent</Badge>
            <Badge tone="neutral">Neutral</Badge>
            <Badge tone="warning">Pending verification</Badge>
          </div>
        </Card>
      </section>

      <section aria-labelledby="sg-forms" className="flex max-w-xl flex-col gap-5">
        <h2 id="sg-forms" className="text-lg font-semibold">
          Form fields
        </h2>
        <TextField label="Full name" required autoComplete="name" />
        <TextField label="Email" type="email" error="Enter a valid email address." />
        <SelectField
          label="Emirate"
          placeholder="Select…"
          options={[
            { value: "dubai", label: "Dubai" },
            { value: "abu_dhabi", label: "Abu Dhabi" },
          ]}
        />
        <TextAreaField label="Notes" hint="Please don't include medical details." />
        <CheckboxField label="WhatsApp updates" hint="Optional. You can opt out at any time." />
      </section>
    </Container>
  );
}
