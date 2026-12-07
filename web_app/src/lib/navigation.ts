export interface OriginState {
  from?: string;
}

function isInternalPath(value: unknown): value is string {
  return (
    typeof value === "string" &&
    value.startsWith("/") &&
    !value.startsWith("//")
  );
}

export function readOrigin(state: unknown): string | undefined {
  if (typeof state === "object" && state !== null && "from" in state) {
    return isInternalPath(state.from) ? state.from : undefined;
  }
  return undefined;
}

export function makeOriginState(
  from: string | undefined,
): OriginState | undefined {
  return from ? { from } : undefined;
}
