import { HeroVideo } from "~/components/media/HeroVideo";
import { ButtonAnchor, ButtonLink } from "~/components/ui/Button";
import { Card, Container, DisplayHeading, Eyebrow, Lead, Section } from "~/components/ui/Layout";
import { transformations } from "~/content/media";
import { whatsappLink } from "~/content/site";
import { PackageGrid } from "~/features/packages/PackageGrid";
import { TransformationCard } from "~/features/transformations/TransformationCard";
import { useT } from "~/i18n";
import { en } from "~/i18n/en";

import type { Route } from "./+types/home";

export function meta(): Route.MetaDescriptors {
  return [
    { title: en.meta.homeTitle },
    { name: "description", content: en.meta.homeDescription },
    { property: "og:title", content: en.meta.homeTitle },
    { property: "og:description", content: en.meta.homeDescription },
    { property: "og:type", content: "website" },
  ];
}

export default function Home() {
  const { t } = useT();
  const h = t.home;
  return (
    <>
      {/* 1. Cinematic hero */}
      <section className="relative isolate flex min-h-[86dvh] items-end">
        <HeroVideo label={h.heroTitle} />
        <Container className="pb-16 pt-32 sm:pb-24">
          <Eyebrow>{h.eyebrow}</Eyebrow>
          <DisplayHeading as="h1" className="mt-5 max-w-4xl">
            {h.heroTitle}
          </DisplayHeading>
          <Lead className="mt-6">{h.heroLead}</Lead>
          <div className="mt-8 flex flex-wrap gap-3">
            <ButtonLink to="/booking" size="lg">
              {t.common.bookSession}
            </ButtonLink>
            <ButtonAnchor href={whatsappLink()} variant="outline" size="lg">
              {t.common.whatsapp}
            </ButtonAnchor>
          </div>
        </Container>
      </section>

      {/* 2-3. Brand introduction + value proposition */}
      <Section>
        <div className="grid gap-8 lg:grid-cols-2 lg:items-end">
          <div>
            <Eyebrow>{h.introEyebrow}</Eyebrow>
            <DisplayHeading className="mt-4">{h.introTitle}</DisplayHeading>
          </div>
          <Lead>{h.introBody}</Lead>
        </div>
      </Section>

      {/* 4. Benefits */}
      <Section className="pt-0">
        <h2 className="sr-only">{h.benefitsTitle}</h2>
        <ul className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {h.benefits.map((b, i) => (
            <li key={b.title}>
              <Card className="h-full">
                <p className="font-display text-3xl text-accent-text">0{i + 1}</p>
                <h3 className="mt-3 text-lg font-semibold">{b.title}</h3>
                <p className="mt-2 text-sm text-fg-muted">{b.body}</p>
              </Card>
            </li>
          ))}
        </ul>
      </Section>

      {/* 7. Packages */}
      <Section className="bg-surface">
        <div className="mb-10 flex flex-col gap-3">
          <Eyebrow>{h.packagesEyebrow}</Eyebrow>
          <DisplayHeading>{h.packagesTitle}</DisplayHeading>
        </div>
        <PackageGrid />
      </Section>

      {/* 6. Transformations */}
      <Section>
        <div className="mb-10 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div className="flex flex-col gap-3">
            <Eyebrow>{h.transformationsEyebrow}</Eyebrow>
            <DisplayHeading>{h.transformationsTitle}</DisplayHeading>
            <p className="text-sm text-fg-muted">{h.transformationsBody}</p>
          </div>
          <ButtonLink to="/transformations" variant="secondary">
            {h.transformationsCta}
          </ButtonLink>
        </div>
        <div className="grid gap-6 md:grid-cols-3">
          {transformations.slice(0, 3).map((pair, i) => (
            <TransformationCard key={pair.id} pair={pair} index={i} />
          ))}
        </div>
      </Section>

      {/* 8. How it works */}
      <Section className="bg-surface">
        <DisplayHeading className="mb-10">{h.stepsTitle}</DisplayHeading>
        <ol className="grid gap-6 md:grid-cols-4">
          {h.steps.map((s, i) => (
            <li key={s.title} className="flex flex-col gap-3 border-t-2 border-accent pt-5">
              <span className="font-display text-4xl text-fg-subtle">{i + 1}</span>
              <h3 className="text-lg font-semibold">{s.title}</h3>
              <p className="text-sm text-fg-muted">{s.body}</p>
            </li>
          ))}
        </ol>
      </Section>

      {/* 5 + 9. Locations and trainer */}
      <Section>
        <div className="grid gap-6 lg:grid-cols-2">
          <Card>
            <h2 className="font-display text-3xl uppercase">{h.locationsTitle}</h2>
            <p className="mt-3 text-fg-muted">{h.locationsBody}</p>
            <ul className="mt-5 flex flex-wrap gap-2">
              {h.locations.map((l) => (
                <li key={l} className="rounded-md border border-border px-3 py-1.5 text-sm">
                  {l}
                </li>
              ))}
            </ul>
            <p className="mt-5 text-xs text-fg-subtle">{h.locationsNote}</p>
          </Card>
          <Card>
            <h2 className="font-display text-3xl uppercase">{h.trainerTitle}</h2>
            <p className="mt-3 text-fg-muted">{h.trainerBody}</p>
          </Card>
        </div>
      </Section>

      {/* 10. FAQ */}
      <Section className="bg-surface">
        <DisplayHeading className="mb-8">{h.faqTitle}</DisplayHeading>
        <div className="divide-y divide-border rounded-[var(--radius-card)] border border-border bg-bg">
          {h.faqs.map((f) => (
            <details key={f.q} className="group px-5 py-4 open:bg-surface">
              <summary className="flex cursor-pointer list-none items-center justify-between gap-4 font-semibold">
                {f.q}
                <span
                  aria-hidden="true"
                  className="text-accent-text transition-transform group-open:rotate-45"
                >
                  +
                </span>
              </summary>
              <p className="mt-3 text-sm text-fg-muted">{f.a}</p>
            </details>
          ))}
        </div>
      </Section>

      {/* 11. Final CTA */}
      <Section>
        <Card
          highlighted
          className="flex flex-col items-start gap-6 sm:flex-row sm:items-center sm:justify-between"
        >
          <div>
            <DisplayHeading>{h.finalTitle}</DisplayHeading>
            <p className="mt-3 text-fg-muted">{h.finalBody}</p>
          </div>
          <div className="flex flex-wrap gap-3">
            <ButtonLink to="/booking" size="lg">
              {t.common.bookSession}
            </ButtonLink>
            <ButtonAnchor href={whatsappLink()} variant="secondary" size="lg">
              {t.common.whatsapp}
            </ButtonAnchor>
          </div>
        </Card>
      </Section>
    </>
  );
}
