import { ButtonLink } from "~/components/ui/Button";
import { DisplayHeading, Eyebrow, Lead, Section } from "~/components/ui/Layout";
import { transformations } from "~/content/media";
import { TransformationCard } from "~/features/transformations/TransformationCard";
import { useT } from "~/i18n";
import { en } from "~/i18n/en";

import type { Route } from "./+types/transformations";

export function meta(): Route.MetaDescriptors {
  return [
    { title: en.meta.transformationsTitle },
    { name: "description", content: en.transformations.lead },
  ];
}

export default function Transformations() {
  const { t } = useT();
  const tr = t.transformations;
  return (
    <>
      <Section className="pb-8 sm:pb-12">
        <Eyebrow>{tr.eyebrow}</Eyebrow>
        <DisplayHeading as="h1" className="mt-5">
          {tr.title}
        </DisplayHeading>
        <Lead className="mt-6">{tr.lead}</Lead>
      </Section>
      <Section className="pt-0">
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {transformations.map((pair, i) => (
            <TransformationCard key={pair.id} pair={pair} index={i} />
          ))}
        </div>
        {/* No names, durations or numeric results: none are verified (MEDIA_INVENTORY.md). */}
        <p className="mt-8 max-w-2xl text-xs text-fg-subtle">{tr.disclaimer}</p>
        <ButtonLink to="/booking" className="mt-8">
          {t.common.bookSession}
        </ButtonLink>
      </Section>
    </>
  );
}
