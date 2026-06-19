/** Typed API client for the LinkLytics backend. */

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export interface LinkOut {
  code: string;
  original_url: string;
  created_at: string;
  clicks: number;
}

export interface ShortenResponse {
  code: string;
  short_url: string;
  original_url: string;
}

export interface TimeSeriesPoint {
  date: string;
  clicks: number;
}

export interface StatsResponse {
  code: string;
  original_url: string;
  total_clicks: number;
  series: TimeSeriesPoint[];
}

async function handle<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body?.detail) detail = JSON.stringify(body.detail);
    } catch {
      /* ignore non-JSON error bodies */
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

export async function shortenUrl(url: string): Promise<ShortenResponse> {
  const res = await fetch(`${API_BASE_URL}/api/shorten`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
  return handle<ShortenResponse>(res);
}

export async function fetchLinks(): Promise<LinkOut[]> {
  const res = await fetch(`${API_BASE_URL}/api/links`);
  return handle<LinkOut[]>(res);
}

export async function fetchStats(code: string): Promise<StatsResponse> {
  const res = await fetch(`${API_BASE_URL}/api/links/${code}/stats`);
  return handle<StatsResponse>(res);
}

/** Absolute short URL for a given code, served by the redirect endpoint. */
export function shortUrlFor(code: string): string {
  return `${API_BASE_URL}/${code}`;
}
