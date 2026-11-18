import { API_BASE_URL } from "../config";

export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

interface GetJsonOptions {
  params?: Record<string, string | number>;
  signal?: AbortSignal;
}

export async function getJson<T>(
  path: string,
  { params, signal }: GetJsonOptions = {},
): Promise<T> {
  const query = params
    ? `?${new URLSearchParams(
        Object.entries(params).map(([key, value]) => [key, String(value)]),
      )}`
    : "";

  const response = await fetch(`${API_BASE_URL}${path}${query}`, { signal });

  if (!response.ok) {
    throw new ApiError(
      response.status,
      `Request failed: ${response.status} ${path}`,
    );
  }

  return (await response.json()) as T;
}
