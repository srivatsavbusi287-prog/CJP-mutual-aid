import { getImpactSummary } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function ImpactPage() {
  let impactSummary;
  try {
    impactSummary = await getImpactSummary();
  } catch {
    return (
      <main className="shell">
        <section className="panel empty-results" role="alert">
          <h1 className="page-title">Impact data is temporarily unavailable</h1>
          <p className="muted">The reporting service may be waking up. Please try again shortly.</p>
        </section>
      </main>
    );
  }

  return (
    <main className="shell">
      <section className="panel section">
        <div className="eyebrow">Impact</div>
        <h1 className="page-title">Privacy-safe outcome reporting</h1>
        <p className="muted">
          Public reporting is aggregated only. No beneficiary names, contact
          data, or exact locations belong on this page.
        </p>
      </section>

      <section className="stats-row">
        <div className="stat">
          <strong>{impactSummary.fulfilledThisWeek}</strong>
          <span className="muted">fulfilled this week</span>
        </div>
        <div className="stat">
          <strong>{impactSummary.averageVerificationMinutes} min</strong>
          <span className="muted">average verification time</span>
        </div>
        <div className="stat">
          <strong>{impactSummary.completionRate}%</strong>
          <span className="muted">completion rate</span>
        </div>
      </section>

      <section className="panel section">
        <h2>Methodology</h2>
        <p className="muted">
          Only completed claims contribute to public totals. Small cohorts
          should be suppressed once real data collection begins.
        </p>
      </section>
    </main>
  );
}
