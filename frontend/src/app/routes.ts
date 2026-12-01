import { type RouteConfig, index, layout, route } from "@react-router/dev/routes";

export default [
  layout("routes/_public.tsx", [
    index("routes/home.tsx"),
    route("styleguide", "routes/styleguide.tsx"),
  ]),
] satisfies RouteConfig;
