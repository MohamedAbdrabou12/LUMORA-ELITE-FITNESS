/**
 * Arabic renderings of the brochure's package features (same facts, translated).
 * Keyed by the verbatim English label served by the API; unknown labels fall back to English,
 * so features edited later in the admin still display.
 */
const AR: Record<string, string> = {
  "12 × 1-on-1 Personal Training Sessions": "12 جلسة تدريب شخصي فردية",
  "24 × 1-on-1 Personal Training Sessions": "24 جلسة تدريب شخصي فردية",
  "Training at Home / Residential Gym / Outdoor Location":
    "التدريب في المنزل / نادي المبنى السكني / موقع خارجي",
  "Training at Your Location": "التدريب في موقعك",
  "Initial Fitness Assessment": "تقييم أولي للياقة",
  "Initial + Progress Fitness Assessment": "تقييم أولي للياقة + تقييم للتقدّم",
  "Comprehensive Fitness Assessment": "تقييم شامل للياقة",
  "Personalized Workout Plan": "خطة تمارين مخصّصة",
  "Personalized Training Program": "برنامج تدريب مخصّص",
  "Fully Customized Training Program": "برنامج تدريب مخصّص بالكامل",
  "Basic Mobility & Flexibility Guidance": "إرشادات أساسية للحركة والمرونة",
  "Strength + Mobility + Conditioning": "القوة + الحركة + اللياقة",
  "Lifestyle & Nutrition Guidance": "إرشادات نمط الحياة والتغذية",
  "Personalized Lifestyle Guidance": "إرشادات مخصّصة لنمط الحياة",
  "Nutrition Guidance": "إرشادات التغذية",
  "WhatsApp Trainer Support": "دعم المدرّب عبر واتساب",
  "WhatsApp Support": "دعم عبر واتساب",
  "Progress Tracking": "متابعة التقدّم",
  "Detailed Progress Tracking": "متابعة تفصيلية للتقدّم",
  "Regular Trainer Check-ins": "متابعة دورية من المدرّب",
  "Regular Progress Reviews": "مراجعات دورية للتقدّم",
  "Flexible Session Scheduling": "جدولة مرنة للجلسات",
  "Flexible Scheduling": "جدولة مرنة",
  "Premium 1-on-1 Personal Training": "تدريب شخصي فردي مميّز",
  "Priority Trainer Selection": "أولوية في اختيار المدرّب",
  "Priority Support": "دعم بأولوية",
  "Session Freeze Option": "خيار تجميد الجلسات",
};

const AR_IDEAL: Record<string, string> = {
  "Clients who want to start building a consistent fitness routine.":
    "العملاء الذين يرغبون في بدء بناء روتين لياقة ثابت.",
  "Clients committed to long-term progress and lifestyle change.":
    "العملاء الملتزمون بتقدّم طويل الأمد وتغيير نمط الحياة.",
  "Clients looking for a more personalized, premium wellness experience.":
    "العملاء الباحثون عن تجربة عافية مميّزة وأكثر تخصيصًا.",
};

export function featureLabel(label: string, locale: "en" | "ar"): string {
  return locale === "ar" ? (AR[label] ?? label) : label;
}

export function idealForLabel(text: string, locale: "en" | "ar"): string {
  return locale === "ar" ? (AR_IDEAL[text] ?? text) : text;
}
