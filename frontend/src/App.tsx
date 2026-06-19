import { useCallback, useEffect, useState } from "react";
import {
  fetchLinks,
  fetchStats,
  shortenUrl,
  shortUrlFor,
  type LinkOut,
  type StatsResponse,
} from "./api";
import ClicksChart from "./components/ClicksChart";

export default function App() {
  const [url, setUrl] = useState("");
  const [links, setLinks] = useState<LinkOut[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [stats, setStats] = useState<StatsResponse | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [copied, setCopied] = useState<string | null>(null);

  const loadLinks = useCallback(async () => {
    try {
      setLinks(await fetchLinks());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load links");
    }
  }, []);

  useEffect(() => {
    void loadLinks();
  }, [loadLinks]);

  useEffect(() => {
    if (!selected) {
      setStats(null);
      return;
    }
    let active = true;
    fetchStats(selected)
      .then((s) => active && setStats(s))
      .catch((e) => active && setError(e instanceof Error ? e.message : "Failed to load stats"));
    return () => {
      active = false;
    };
  }, [selected, links]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await shortenUrl(url.trim());
      setUrl("");
      await loadLinks();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to shorten URL");
    } finally {
      setSubmitting(false);
    }
  }

  async function copyLink(code: string) {
    try {
      await navigator.clipboard.writeText(shortUrlFor(code));
      setCopied(code);
      setTimeout(() => setCopied((c) => (c === code ? null : c)), 1500);
    } catch {
      setError("Could not copy to clipboard");
    }
  }

  return (
    <div className="app">
      <header className="hero">
        <div className="brand">
          <span className="logo">LL</span>
          <h1>LinkLytics</h1>
        </div>
        <p className="tagline">
          Shorten any URL and watch the clicks roll in — with real-time analytics.
        </p>
      </header>

      <main className="container">
        <section className="card shorten-card">
          <form onSubmit={handleSubmit} className="shorten-form">
            <input
              type="url"
              required
              placeholder="https://example.com/very/long/url"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              aria-label="URL to shorten"
            />
            <button type="submit" disabled={submitting}>
              {submitting ? "Shortening…" : "Shorten"}
            </button>
          </form>
          {error && <p className="error">{error}</p>}
        </section>

        <section className="card">
          <h2>Your Links</h2>
          {links.length === 0 ? (
            <p className="muted">No links yet. Shorten your first URL above.</p>
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>Short link</th>
                    <th>Destination</th>
                    <th className="num">Clicks</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {links.map((link) => (
                    <tr
                      key={link.code}
                      className={selected === link.code ? "selected" : ""}
                      onClick={() => setSelected(link.code)}
                    >
                      <td>
                        <a
                          href={shortUrlFor(link.code)}
                          target="_blank"
                          rel="noreferrer"
                          onClick={(e) => e.stopPropagation()}
                        >
                          /{link.code}
                        </a>
                      </td>
                      <td className="dest" title={link.original_url}>
                        {link.original_url}
                      </td>
                      <td className="num">
                        <span className="badge">{link.clicks}</span>
                      </td>
                      <td>
                        <button
                          className="ghost"
                          onClick={(e) => {
                            e.stopPropagation();
                            void copyLink(link.code);
                          }}
                        >
                          {copied === link.code ? "Copied!" : "Copy"}
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>

        {selected && stats && (
          <section className="card">
            <div className="stats-head">
              <h2>
                Analytics for <code>/{stats.code}</code>
              </h2>
              <span className="total">
                {stats.total_clicks} total click{stats.total_clicks === 1 ? "" : "s"}
              </span>
            </div>
            <ClicksChart series={stats.series} />
          </section>
        )}
      </main>

      <footer className="footer">
        Built with FastAPI, React, and Recharts.
      </footer>
    </div>
  );
}
