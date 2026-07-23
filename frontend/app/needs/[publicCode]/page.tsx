import { notFound } from "next/navigation";
import { HelpOfferForm } from "@/components/help-offer-form";
import { ApiError, getPublicNeed } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function NeedDetailPage({
  params,
}: {
  params: Promise<{ publicCode: string }>;
}) {
  const { publicCode } = await params;
  let need;
  try {
    need = await getPublicNeed(publicCode);
  } catch (error) {
    if (error instanceof ApiError && error.status === 404) {
      notFound();
    }
    return (
      <main className="shell">
        <section className="panel empty-results" role="alert">
          <h1 className="page-title">Request service unavailable</h1>
          <p className="muted">This verified request could not be loaded. Please try again shortly.</p>
        </section>
      </main>
    );
  }

  return (
    <main className="shell">
      <section className="panel section">
        <div className="eyebrow">Verified Need</div>
        <h1 className="page-title">{need.summary}</h1>
        <p className="muted">{need.description}</p>
        <div className="badge-row">
          <span className={`badge ${need.urgency.toLowerCase()}`}>{need.urgency}</span>
          <span className="badge">{need.category}</span>
          <span className="badge">{need.area}</span>
        </div>
      </section>

      <section className="panel section">
        <h2>Need details</h2>
        <p className="muted">
          Estimated cost: {need.currency} {need.costMin} to {need.costMax}
        </p>
        <p className="muted">Verification time: {need.verifiedAt}</p>
        <p className="muted">
          Contact and exact handoff instructions stay protected until claim and
          any required coordinator review are complete.
        </p>
      </section>

      <HelpOfferForm need={need} />
    </main>
  );
}
