import { ButtonAnchor, ButtonLink } from "~/components/ui/Button";
import { Card, DisplayHeading, Eyebrow, Lead, Section } from "~/components/ui/Layout";
import { site, whatsappLink } from "~/content/site";
import { ContactForm } from "~/features/contact/ContactForm";
import { useT } from "~/i18n";
import { en } from "~/i18n/en";

import type { Route } from "./+types/contact";

export function meta(): Route.MetaDescriptors {
  return [{ title: en.meta.contactTitle }, { name: "description", content: en.contact.lead }];
}

export default function Contact() {
  const { t } = useT();
  const c = t.contact;
  return (
    <>
      <Section className="pb-8 sm:pb-12">
        <Eyebrow>{c.eyebrow}</Eyebrow>
        <DisplayHeading as="h1" className="mt-5">
          {c.title}
        </DisplayHeading>
        <Lead className="mt-6">{c.lead}</Lead>
      </Section>
      <Section className="pt-0">
        <div className="grid gap-6 md:grid-cols-3">
          <Card highlighted className="flex flex-col gap-4">
            <h2 className="font-display text-2xl uppercase">{c.whatsappTitle}</h2>
            <p className="text-lg" dir="ltr">
              {site.phoneDisplay}
            </p>
            <ButtonAnchor href={whatsappLink()} block>
              {t.common.whatsapp}
            </ButtonAnchor>
          </Card>
          <Card className="flex flex-col gap-4">
            <h2 className="font-display text-2xl uppercase">{c.phoneTitle}</h2>
            <p className="text-lg" dir="ltr">
              {site.phoneDisplay}
            </p>
            <ButtonAnchor href={site.phoneHref} variant="secondary" block>
              {t.common.call}
            </ButtonAnchor>
          </Card>
          <Card className="flex flex-col gap-4">
            <h2 className="font-display text-2xl uppercase">{c.bookingTitle}</h2>
            <p className="text-fg-muted">{c.bookingBody}</p>
            <ButtonLink to="/booking" variant="secondary" block>
              {t.common.bookSession}
            </ButtonLink>
          </Card>
        </div>
        {/* Email and social links appear automatically once verified in content/site.ts (OQ-22). */}
      </Section>
      <Section className="pt-0">
        <div className="grid gap-10 lg:grid-cols-[1fr_1.4fr]">
          <div>
            <h2 className="font-display text-4xl uppercase">{c.formTitle}</h2>
            <p className="mt-4 text-fg-muted">{c.formBody}</p>
          </div>
          <ContactForm />
        </div>
      </Section>
    </>
  );
}
