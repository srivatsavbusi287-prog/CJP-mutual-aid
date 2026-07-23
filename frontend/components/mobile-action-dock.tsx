import Link from "next/link";

export function MobileActionDock() {
  return (
    <div className="dock" aria-label="Primary actions">
      <div className="dock-inner">
        <Link className="button" href="/request-help">
          Request help
        </Link>
        <Link className="button-secondary" href="/needs">
          Offer help
        </Link>
      </div>
    </div>
  );
}
