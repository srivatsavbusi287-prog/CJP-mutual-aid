import Link from "next/link";

export function GlobalHeader() {
  return (
    <header className="topbar">
      <div className="topbar-inner">
        <Link className="brand" href="/">
          <span className="brand-mark">CJP</span>
          <span className="brand-name">Mutual Aid</span>
        </Link>
        <nav aria-label="Primary">
          <Link href="/needs">Needs</Link>
          <Link href="/#how-it-works">Process</Link>
          <Link href="/impact">Impact</Link>
          <span className="language-label" aria-label="Current language">EN / HI</span>
          <Link className="nav-contact" href="/request-help">Request help</Link>
        </nav>
      </div>
    </header>
  );
}
