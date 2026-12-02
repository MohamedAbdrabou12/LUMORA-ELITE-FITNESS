import { DisplayHeading, Eyebrow, Lead, Section } from "~/components/ui/Layout";
import { BookingForm } from "~/features/booking/BookingForm";
import { useT } from "~/i18n";
import { en } from "~/i18n/en";

import type { Route } from "./+types/booking";

export function meta(): Route.MetaDescriptors {
  return [{ title: en.meta.bookingTitle }, { name: "description", content: en.booking.lead }];
}

export default function Booking() {
  const { t } = useT();
  return (
    <Section>
      <div className="mx-auto max-w-3xl">
        <Eyebrow>{t.booking.eyebrow}</Eyebrow>
        <DisplayHeading as="h1" className="mt-5">
          {t.booking.title}
        </DisplayHeading>
        <Lead className="mt-4 mb-10">{t.booking.lead}</Lead>
        <BookingForm />
      </div>
    </Section>
  );
}
