import { ButtonAnchor, ButtonLink } from "~/components/ui/Button";
import { Card, DisplayHeading, Eyebrow, Lead, Section } from "~/components/ui/Layout";
import { whatsappLink } from "~/content/site";
import { useT } from "~/i18n";
import { en } from "~/i18n/en";

import type { Route } from "./+types/about";

export function meta(): Route.MetaDescriptors {
  return [{ title: en.meta.aboutTitle }, { name: "description", content: en.about.lead }];
}

export default function About() {
  const { t } = useT();
  const a = t.about;
  return (
    <>
      <Section>
        <Eyebrow>{a.eyebrow}</Eyebrow>
        <DisplayHeading as="h1" className="mt-5 max-w-4xl">
          {a.title}
        </DisplayHeading>
        <Lead className="mt-6">{a.lead}</Lead>
      </Section>
      <Section className="bg-surface">
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <h2 className="font-display text-3xl uppercase">{a.philosophyTitle}</h2>
            <ul className="mt-5 flex flex-col gap-4 text-fg-muted">
              {a.philosophy.map((p) => (
                <li key={p} className="border-s-2 border-accent ps-4">
                  {p}
                </li>
              ))}
            </ul>
          </Card>
          <Card>
            <h2 className="font-display text-3xl uppercase">{a.servicesTitle}</h2>
            <ul className="mt-5 grid gap-3 sm:grid-cols-2">
              {a.services.map((s) => (
                <li key={s} className="rounded-md border border-border bg-bg px-3 py-2 text-sm">
                  {s}
                </li>
              ))}
            </ul>
          </Card>
        </div>
      </Section>
      <Section>
        <h2 className="font-display text-3xl uppercase">{a.trainersTitle}</h2>
        {/* Trainer bios and qualifications are published only once verified (OQ-03/04). */}
        <p className="mt-3 text-fg-muted">{a.trainersBody}</p>
        <div className="mt-8 flex flex-wrap gap-3">
          <ButtonLink to="/booking">{t.common.bookSession}</ButtonLink>
          <ButtonAnchor href={whatsappLink()} variant="secondary">
            {t.common.whatsapp}
          </ButtonAnchor>
        </div>
      </Section>
    </>
  );
}
