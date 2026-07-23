import type { ImpactSummary, PublicNeed } from "./types";

type ApiPublicNeed = {
  public_code: string;
  category: string;
  urgency: string;
  public_summary: string;
  public_description: string;
  public_location_label: string;
  estimated_cost_min: number;
  estimated_cost_max: number;
  currency: string;
  verification_time: string;
  verification_attestation: string;
  status: string;
};

type ApiImpactSummary = {
  open_needs: number;
  fulfilled_this_week: number;
  active_volunteers: number;
  average_verification_minutes: number;
  completion_rate: number;
};

const DEFAULT_API_URL = "http://127.0.0.1:8000/api/v1";

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export function apiUrl(path: string): string {
  const baseUrl = (process.env.NEXT_PUBLIC_API_URL || DEFAULT_API_URL).replace(/\/$/, "");
  return `${baseUrl}${path.startsWith("/") ? path : `/${path}`}`;
}

async function fetchApi<T>(path: string, signal?: AbortSignal): Promise<T> {
  const response = await fetch(apiUrl(path), {
    cache: "no-store",
    headers: { Accept: "application/json" },
    signal: signal ?? AbortSignal.timeout(75_000),
  });
  if (!response.ok) {
    throw new ApiError(`API request failed with status ${response.status}`, response.status);
  }
  return (await response.json()) as T;
}

function formatVerificationTime(value: string): string {
  return new Intl.DateTimeFormat("en-IN", {
    dateStyle: "medium",
    timeStyle: "short",
    timeZone: "Asia/Kolkata",
  }).format(new Date(value));
}

function toPublicNeed(need: ApiPublicNeed): PublicNeed {
  const urgency = `${need.urgency.charAt(0).toUpperCase()}${need.urgency.slice(1).toLowerCase()}`;
  return {
    publicCode: need.public_code,
    category: need.category,
    urgency: urgency as PublicNeed["urgency"],
    area: need.public_location_label,
    summary: need.public_summary,
    description: need.public_description,
    costMin: need.estimated_cost_min,
    costMax: need.estimated_cost_max,
    currency: need.currency,
    verifiedAt: formatVerificationTime(need.verification_time),
  };
}

export async function getPublicNeeds(signal?: AbortSignal): Promise<PublicNeed[]> {
  const needs = await fetchApi<ApiPublicNeed[]>("/requests", signal);
  return needs.map(toPublicNeed);
}

export async function getPublicNeed(
  publicCode: string,
  signal?: AbortSignal,
): Promise<PublicNeed> {
  const need = await fetchApi<ApiPublicNeed>(
    `/requests/${encodeURIComponent(publicCode)}`,
    signal,
  );
  return toPublicNeed(need);
}

export async function getImpactSummary(signal?: AbortSignal): Promise<ImpactSummary> {
  const summary = await fetchApi<ApiImpactSummary>("/impact/summary", signal);
  return {
    openNeeds: summary.open_needs,
    fulfilledThisWeek: summary.fulfilled_this_week,
    activeVolunteers: summary.active_volunteers,
    averageVerificationMinutes: summary.average_verification_minutes,
    completionRate: summary.completion_rate,
  };
}
