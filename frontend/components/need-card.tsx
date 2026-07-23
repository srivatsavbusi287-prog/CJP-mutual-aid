import Link from "next/link";
import type { PublicNeed } from "@/lib/types";

export function NeedCard({
  need,
  onOffer,
}: {
  need: PublicNeed;
  onOffer?: (need: PublicNeed) => void;
}) {
  return (
    <article className="need-card">
      <div className="badge-row">
        <span className={`badge ${need.urgency.toLowerCase()}`}>{need.urgency}</span>
        <span className="badge">{need.category}</span>
        <span className="badge">{need.area}</span>
      </div>
      <h3>{need.summary}</h3>
      <p className="muted">{need.description}</p>
      <div className="need-meta">
        <p><span>Estimated support</span><strong>{need.currency} {need.costMin} to {need.costMax}</strong></p>
        <p><span>Verified</span><strong>{need.verifiedAt}</strong></p>
      </div>
      <div className="need-card-actions">
        <Link className="button-secondary" href={`/needs/${need.publicCode}`}>View details</Link>
        {onOffer ? <button className="button offer-button" type="button" onClick={() => onOffer(need)}>I can help</button> : null}
      </div>
    </article>
  );
}
