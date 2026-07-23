import Link from "next/link";

export function GlobalFooter() {
  return (
    <footer className="site-footer">
      <div className="footer-inner">
        <div className="footer-statement">
          <span className="eyebrow">CJP Mutual Aid</span>
          <p>Verified help, carried directly.</p>
        </div>
        <div className="footer-links">
          <Link href="/needs">Verified needs</Link>
          <Link href="/request-help">Request help</Link>
          <Link href="/impact">Impact</Link>
        </div>
      </div>
      <div className="footer-meta">
        <span>Jantar Mantar, New Delhi</span>
        <span>Privacy-safe by design</span>
        <span>&copy; 2026 CJP</span>
      </div>
    </footer>
  );
}
