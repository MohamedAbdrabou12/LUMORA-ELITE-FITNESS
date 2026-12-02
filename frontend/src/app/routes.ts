import { type RouteConfig, index, layout, route } from "@react-router/dev/routes";

export default [
  layout("routes/_public.tsx", [
    index("routes/home.tsx"),
    route("about", "routes/about.tsx"),
    route("programs", "routes/programs.tsx"),
    route("transformations", "routes/transformations.tsx"),
    route("contact", "routes/contact.tsx"),
    route("booking", "routes/booking.tsx"),
    route("styleguide", "routes/styleguide.tsx"),
  ]),
] satisfies RouteConfig;
