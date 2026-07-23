import Link from "next/link";
import { HomeHeroVideo } from "@/components/home-hero-video";
import { NeedCard } from "@/components/need-card";
import { getImpactSummary, getPublicNeeds } from "@/lib/api";
import type { ImpactSummary, PublicNeed } from "@/lib/types";

export const dynamic = "force-dynamic";

const emptyImpact: ImpactSummary = {
  openNeeds: 0,
  fulfilledThisWeek: 0,
  activeVolunteers: 0,
  averageVerificationMinutes: 0,
  completionRate: 0,
};

export default async function HomePage() {
  let featuredNeeds: PublicNeed[] = [];
  let impactSummary = emptyImpact;
  let apiUnavailable = false;

  try {
    const [needs, impact] = await Promise.all([getPublicNeeds(), getImpactSummary()]);
    featuredNeeds = needs.slice(0, 3);
    impactSummary = impact;
  } catch {
    apiUnavailable = true;
  }

  return (
    <main className="shell home-shell">
      <section className="home-column-hero">
        <div className="home-hero-copy-block">
          <div className="eyebrow tag-label"><span /> Verified direct help</div>
          <h1>Help that moves with clarity.</h1>
          <p className="hero-copy">
            CJP connects people near Jantar Mantar with verified help for food,
            water, travel, hygiene, medicine pickup, and trusted referrals.
          </p>
          <div className="cta-row">
            <Link className="button" href="/request-help">
              Request help <span aria-hidden="true">&#8599;</span>
            </Link>
            <Link className="button-secondary" href="/needs">
              See verified needs <span aria-hidden="true">&#8594;</span>
            </Link>
          </div>
          <p className="hero-trust-note">Privacy-safe requests &middot; Coordinator-reviewed &middot; Direct fulfillment</p>
        </div>

        <div className="hero-product-stage">
          <div className="halftone-map" aria-hidden="true">
            <span className="halftone-land halftone-land-one" />
            <span className="halftone-land halftone-land-two" />
            <span className="halftone-land halftone-land-three" />
          </div>
          <HomeHeroVideo />
          <div className="hero-data-card">
            <span>Open verified needs</span>
            <strong>{impactSummary.openNeeds}</strong>
            <small>Live in Jantar Mantar</small>
          </div>
          <div className="hero-status-card">
            <span className="status-dot" />
            <div><strong>Network active</strong><small>Updated today</small></div>
          </div>
        </div>
      </section>

      <section className="section process-section" id="how-it-works">
        <div className="section-heading-row">
          <div>
            <div className="eyebrow">How it works</div>
            <h2>Three steps.<br />One protected connection.</h2>
          </div>
        </div>

        <aside className="process-principle" aria-label="CJP platform role">
          <div>
            <span className="process-principle-label">Our role</span>
            <h3>We connect. We do not collect.</h3>
            <p>
              CJP Mutual-Aid does not accept, hold, transfer, or distribute
              money or goods. The platform connects verified requesters and
              helpers so they can coordinate support directly through a
              protected handoff.
            </p>
          </div>
          <ul className="process-safeguards" aria-label="Requester safeguards">
            <li>Contact details stay encrypted and private</li>
            <li>Public requests are reviewed and redacted</li>
            <li>Exact location coordinates are never stored</li>
          </ul>
        </aside>

        <div className="process-list">
          <article className="process-step">
            <span>01</span>
            <h3>Request</h3>
            <p className="muted">
              Share only the minimum details needed to respond. Your email
              remains private, and the optional 5 km check does not store your
              exact coordinates.
            </p>
          </article>
          <article className="process-step">
            <span>02</span>
            <h3>Verify</h3>
            <p className="muted">
              CJP coordinators review requests, reduce duplication, and publish
              only a redacted summary. Sensitive contact and handoff details
              never appear publicly.
            </p>
          </article>
          <article className="process-step">
            <span>03</span>
            <h3>Connect</h3>
            <p className="muted">
              A helper offers support and coordinates directly with the
              requester after review. CJP facilitates the connection but never
              takes custody of money or goods.
            </p>
          </article>
        </div>
      </section>

      <section className="home-service-strip">
        <div className="section-intro">
          <div className="eyebrow tag-label"><span /> Built for direct action</div>
          <p>
            Public request cards show only general area, urgency, verification
            time, and what is needed. No direct identifiers are exposed.
          </p>
        </div>
        <h2>Trustworthy coordination, from request to handoff.</h2>
        <div className="pill-row home-service-pills">
          <span className="pill">01 &nbsp; Hindi + English</span>
          <span className="pill">02 &nbsp; Low-bandwidth first</span>
          <span className="pill">03 &nbsp; Tracked fulfillment</span>
        </div>
      </section>

      <section className="section home-impact-band" aria-label="Current impact">
        <div className="eyebrow">Live network</div>
        <div className="stats-row">
          <div className="stat">
            <strong>{impactSummary.openNeeds}</strong>
            <span className="muted">open verified needs</span>
          </div>
          <div className="stat">
            <strong>{impactSummary.fulfilledThisWeek}</strong>
            <span className="muted">fulfilled this week</span>
          </div>
          <div className="stat">
            <strong>{impactSummary.activeVolunteers}</strong>
            <span className="muted">active volunteers</span>
          </div>
        </div>
      </section>

      <section className="section home-needs-section">
        <div className="section-heading-row">
          <div>
            <div className="eyebrow">Current priorities</div>
            <h2>Help where it matters now.</h2>
          </div>
          <Link className="text-link" href="/needs">View all needs <span aria-hidden="true">&#8594;</span></Link>
        </div>
        {apiUnavailable ? (
          <div className="panel empty-results" role="status">
            <h2>Live needs are temporarily unavailable</h2>
            <p className="muted">The request service may be waking up. Please try again shortly.</p>
          </div>
        ) : (
          <div className="card-grid">
            {featuredNeeds.map((need) => (
              <NeedCard key={need.publicCode} need={need} />
            ))}
          </div>
        )}
      </section>

    </main>
  );
}
