import { useApiHealth } from "./useApiHealth";

/** Development aid: shows whether the frontend can reach the API and database. */
export function ApiStatus() {
  const { isPending, isError, error } = useApiHealth();

  let label = "Checking API…";
  let tone = "bg-zinc-500";
  if (!isPending && !isError) {
    label = "API and database connected";
    tone = "bg-emerald-500";
  } else if (isError) {
    label = `API unavailable: ${error instanceof Error ? error.message : "unknown error"}`;
    tone = "bg-red-500";
  }

  return (
    <p role="status" aria-live="polite" className="inline-flex items-center gap-2 text-sm">
      <span aria-hidden="true" className={`size-2 rounded-full ${tone}`} />
      {label}
    </p>
  );
}
