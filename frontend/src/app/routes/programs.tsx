import { DisplayHeading, Eyebrow, Lead, Section } from "~/components/ui/Layout";
import { PackageComparison, PackageGrid } from "~/features/packages/PackageGrid";
import { useT } from "~/i18n";
import { en } from "~/i18n/en";

import type { Route } from "./+types/programs";

export function meta(): Route.MetaDescriptors {
  return [{ title: en.meta.programsTitle }, { name: "description", content: en.programs.lead }];
}

export default function Programs() {
  const { t } = useT();
  const p = t.programs;
  return (
    <>
      <Section className="pb-8 sm:pb-12">
        <Eyebrow>{p.eyebrow}</Eyebrow>
        <DisplayHeading as="h1" className="mt-5">
          {p.title}
        </DisplayHeading>
        <Lead className="mt-6">{p.lead}</Lead>
      </Section>
      <Section className="pt-0">
        <PackageGrid />
      </Section>
      <Section className="bg-surface">
        <h2 className="mb-6 font-display text-3xl uppercase">{p.compareTitle}</h2>
        <PackageComparison />
        <p className="mt-4 text-xs text-fg-subtle">{p.note}</p>
      </Section>
    </>
  );
}
