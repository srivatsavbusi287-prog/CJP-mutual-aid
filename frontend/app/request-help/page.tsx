"use client";

import { FormEvent, useRef, useState } from "react";
import { apiUrl } from "@/lib/api";

const specificNeedOptions = {
  meals: [
    { value: "prepared-meal", label: "Prepared meal" },
    { value: "drinking-water", label: "Drinking water" },
    { value: "dry-ration-kit", label: "Dry ration kit" },
    { value: "infant-food", label: "Infant food" },
  ],
  travel: [
    { value: "train-ticket", label: "Train ticket" },
    { value: "bus-ticket", label: "Bus ticket" },
    { value: "local-transport", label: "Local transport" },
    { value: "return-journey", label: "Return journey support" },
  ],
  hygiene: [
    { value: "personal-hygiene-kit", label: "Personal hygiene kit" },
    { value: "menstrual-care-items", label: "Menstrual care items" },
    { value: "clothing", label: "Clothing" },
    { value: "blanket-bedding", label: "Blanket or bedding" },
  ],
  medicine: [
    { value: "prescription-pickup", label: "Prescription pickup" },
    { value: "medicine-cost-support", label: "Medicine cost support" },
    { value: "pharmacy-delivery", label: "Pharmacy delivery" },
    { value: "appointment-transport", label: "Transport to a medical appointment" },
  ],
  shelter: [
    { value: "emergency-night-shelter", label: "Emergency night shelter" },
    { value: "family-shelter", label: "Family shelter" },
    { value: "women-safe-shelter", label: "Women-safe shelter" },
    { value: "shelter-referral", label: "Shelter referral or guidance" },
  ],
  mobility: [
    { value: "wheelchair-transport", label: "Wheelchair-accessible transport" },
    { value: "mobility-aid", label: "Mobility aid" },
    { value: "assisted-travel", label: "Assisted travel" },
    { value: "volunteer-escort", label: "Volunteer escort" },
  ],
} as const;

type NeedType = keyof typeof specificNeedOptions;
type LocationDecision = "inside" | "outside" | "uncertain";
type LocationFallbackReason =
  | "permission-denied"
  | "position-unavailable"
  | "timeout"
  | "unsupported"
  | "manual-review";

type LocationEvidence = {
  latitude: number;
  longitude: number;
  accuracy_meters: number;
};

const needOptions: { value: NeedType; label: string; detail: string }[] = [
  { value: "meals", label: "Meals & water", detail: "Prepared food or drinking water" },
  { value: "travel", label: "Travel", detail: "Train, bus, or local transport" },
  { value: "hygiene", label: "Hygiene", detail: "Hygiene supplies or clothing" },
  { value: "medicine", label: "Medicine pickup", detail: "Help collecting prescribed medicine" },
  { value: "shelter", label: "Shelter referral", detail: "Connection to safe temporary shelter" },
  { value: "mobility", label: "Mobility support", detail: "Accessible transport or assistance" },
];

export default function RequestHelpPage() {
  const [selectedNeed, setSelectedNeed] = useState<NeedType | "">("");
  const [trackingCode, setTrackingCode] = useState("");
  const [locationDecision, setLocationDecision] = useState<LocationDecision | null>(null);
  const [locationEvidence, setLocationEvidence] = useState<LocationEvidence | null>(null);
  const [locationFallbackReason, setLocationFallbackReason] =
    useState<LocationFallbackReason | null>(null);
  const [locationState, setLocationState] =
    useState<"idle" | "checking" | "captured" | "manual">("idle");
  const [submitError, setSubmitError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const idempotencyKey = useRef<string | null>(null);
  const idempotencyPayload = useRef<string | null>(null);

  function selectManualReview(reason: LocationFallbackReason = "manual-review") {
    setLocationEvidence(null);
    setLocationFallbackReason(reason);
    setLocationState("manual");
    setSubmitError("");
  }

  function checkLocation() {
    setSubmitError("");

    if (!("geolocation" in navigator)) {
      selectManualReview("unsupported");
      return;
    }

    setLocationState("checking");
    navigator.geolocation.getCurrentPosition(
      (position) => {
        setLocationEvidence({
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
          accuracy_meters: position.coords.accuracy,
        });
        setLocationFallbackReason(null);
        setLocationState("captured");
      },
      (error) => {
        const reason: LocationFallbackReason =
          error.code === error.PERMISSION_DENIED
            ? "permission-denied"
            : error.code === error.TIMEOUT
              ? "timeout"
              : "position-unavailable";
        selectManualReview(reason);
      },
      {
        enableHighAccuracy: true,
        maximumAge: 0,
        timeout: 10_000,
      },
    );
  }

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;

    if (!form.reportValidity()) {
      return;
    }

    if (!locationEvidence && !locationFallbackReason) {
      setSubmitError(
        "Check your location or choose manual review before submitting.",
      );
      return;
    }

    const formData = new FormData(form);
    setIsSubmitting(true);
    setSubmitError("");
    const body = JSON.stringify({
      need: formData.get("need"),
      need_detail: formData.get("needDetail"),
      name: formData.get("name"),
      email: formData.get("email"),
      instagram_id: formData.get("instagramId"),
      details: formData.get("details"),
      location: locationEvidence,
      location_fallback_reason: locationFallbackReason,
      consent: formData.get("consent") === "on",
    });

    if (!idempotencyKey.current || idempotencyPayload.current !== body) {
      idempotencyKey.current = crypto.randomUUID();
      idempotencyPayload.current = body;
    }

    try {
      const response = await fetch(
        apiUrl("/intake"),
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Idempotency-Key": idempotencyKey.current,
          },
          body,
        },
      );

      if (!response.ok) {
        if (response.status === 409) {
          setSubmitError(
            "These details changed during a retry. Please submit again.",
          );
        } else if (response.status === 429) {
          setSubmitError(
            "Too many requests were sent. Please wait a minute and try again.",
          );
        } else {
          setSubmitError(
            "The request could not be submitted. Review the form and try again.",
          );
        }
        return;
      }

      const receipt = (await response.json()) as {
        tracking_code: string;
        location_decision: LocationDecision;
      };
      setTrackingCode(receipt.tracking_code);
      setLocationDecision(receipt.location_decision);
      setLocationEvidence(null);
      setLocationFallbackReason(null);
      idempotencyKey.current = null;
      idempotencyPayload.current = null;
      window.scrollTo({ top: 0, behavior: "smooth" });
    } catch {
      setSubmitError(
        "We could not reach the request service. Please check that the backend is running and try again.",
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  if (trackingCode) {
    return (
      <main className="shell request-shell">
        <section className="panel section confirmation-card" aria-live="polite">
          <div className="confirmation-mark" aria-hidden="true">✓</div>
          <div className="eyebrow">Request received</div>
          <h1 className="request-title">Your request is ready for review</h1>
          <p className="muted request-intro">
            A CJP coordinator will use your email address if more
            information is needed. Keep this private tracking code.
          </p>
          <div className={`location-result location-result-${locationDecision}`}>
            <strong>
              {locationDecision === "inside"
                ? "Within the 5 km service area"
                : "Coordinator review required"}
            </strong>
            <span>
              {locationDecision === "inside"
                ? "Your browser reading was within the Jantar Mantar service area."
                : locationDecision === "outside"
                  ? "The reading appears outside the service area. This is not a fraud decision; a coordinator will review available options."
                  : "The location could not be confirmed accurately. A coordinator will review your request."}
            </span>
          </div>
          <div className="tracking-code">
            <span>Tracking code</span>
            <strong>{trackingCode}</strong>
          </div>
          <button
            className="button button-control"
            type="button"
            onClick={() => {
              setTrackingCode("");
              setLocationDecision(null);
              setLocationEvidence(null);
              setLocationFallbackReason(null);
              setLocationState("idle");
            }}
          >
            Submit another request
          </button>
        </section>
      </main>
    );
  }

  return (
    <main className="shell request-shell">
      <section className="panel request-hero">
        <div>
          <div className="eyebrow">Request Help</div>
          <h1 className="request-title">Tell us what you need</h1>
          <p className="muted request-intro">
            Share only what helps us respond. Your name and email address
            stay private and will never appear on a public request card.
          </p>
        </div>
        <div className="privacy-note">
          <strong>Private by default</strong>
          <span>Only authorized CJP coordinators can view your email address.</span>
        </div>
      </section>

      <form className="intake-form" onSubmit={handleSubmit}>
        <section className="panel form-section">
          <div className="form-section-heading">
            <span className="step-number">1</span>
            <div>
              <h2>What do you need?</h2>
              <p className="muted">Choose the one that best matches your immediate need.</p>
            </div>
          </div>

          <fieldset className="need-options">
            <legend className="sr-only">Select your need</legend>
            {needOptions.map((need) => (
              <label className="need-option" key={need.value}>
                <input
                  type="radio"
                  name="need"
                  value={need.value}
                  checked={selectedNeed === need.value}
                  onChange={() => setSelectedNeed(need.value)}
                  required
                />
                <span className="need-option-copy">
                  <strong>{need.label}</strong>
                  <small>{need.detail}</small>
                </span>
                <span className="radio-mark" aria-hidden="true" />
              </label>
            ))}
          </fieldset>

          {selectedNeed ? (
            <div className="specific-need-panel" aria-live="polite">
              <label htmlFor="need-detail">
                <span>Choose the specific support you need</span>
                <select id="need-detail" name="needDetail" key={selectedNeed} defaultValue="" required>
                  <option value="" disabled>Select a specific option</option>
                  {specificNeedOptions[selectedNeed].map((option) => (
                    <option value={option.value} key={option.value}>{option.label}</option>
                  ))}
                </select>
              </label>
              <p>Required so the right coordinator can respond without asking you to repeat basic details.</p>
            </div>
          ) : (
            <p className="specific-need-prompt">Select a category to see more specific options.</p>
          )}
        </section>

        <section className="panel form-section">
          <div className="form-section-heading">
            <span className="step-number">2</span>
            <div>
              <h2>Are you near Jantar Mantar?</h2>
              <p className="muted">Requests within 5 km can be routed to the local response team.</p>
            </div>
          </div>

          <div className="location-check">
            <div className="location-privacy-copy">
              <strong>One-time private check</strong>
              <p>
                If you choose to check, your browser sends one location reading
                to the CJP server. Exact coordinates are not stored, shown to
                coordinators, or published. Only inside, outside, or uncertain
                is retained.
              </p>
            </div>

            <div className="location-actions">
              <button
                className="button button-control"
                type="button"
                onClick={checkLocation}
                disabled={locationState === "checking"}
              >
                {locationState === "checking"
                  ? "Checking location..."
                  : locationState === "captured"
                    ? "Check again"
                    : "Check my location"}
              </button>
              <button
                className="location-manual-button"
                type="button"
                onClick={() => selectManualReview()}
              >
                Continue with manual review
              </button>
            </div>

            {locationState === "captured" ? (
              <p className="location-feedback location-feedback-success" role="status">
                Location reading captured. The server will check the 5 km
                boundary when you submit; exact coordinates will not be saved.
              </p>
            ) : null}
            {locationState === "manual" ? (
              <p className="location-feedback" role="status">
                Manual review selected. You can submit without sharing your
                location, and this will not be treated as fraud.
              </p>
            ) : null}
          </div>
        </section>

        <section className="panel form-section">
          <div className="form-section-heading">
            <span className="step-number">3</span>
            <div>
              <h2>How can we reach you?</h2>
              <p className="muted">
                Enter your name and email. You can also add an Instagram ID for
                direct coordination.
              </p>
            </div>
          </div>

          <div className="form-grid">
            <label className="field">
              <span>Full name</span>
              <input name="name" type="text" autoComplete="name" placeholder="Your full name" required />
            </label>
            <label className="field">
              <span>Email address</span>
              <input name="email" type="email" autoComplete="email" placeholder="name@example.com" required />
            </label>
            <label className="field field-wide">
              <span>Instagram ID <small>Optional</small></span>
              <input
                name="instagramId"
                type="text"
                autoComplete="off"
                maxLength={31}
                pattern="@?[A-Za-z0-9._]{1,30}"
                placeholder="@your.username"
                title="Use letters, numbers, periods, or underscores"
              />
            </label>
            <label className="field field-wide">
              <span>Anything else we should know? <small>Optional</small></span>
              <textarea name="details" rows={4} maxLength={500} placeholder="Quantity, urgency, general location, or another useful detail" />
            </label>
          </div>
        </section>

        <section className="panel form-section consent-section">
          <div>
            <label className="consent-row">
              <input name="consent" type="checkbox" required />
              <span>
                I consent to CJP using these details to coordinate this request.
                My email and Instagram ID stay private and never appear on the
                public request.
              </span>
            </label>
            {submitError ? <p className="form-error" role="alert">{submitError}</p> : null}
          </div>
          <button className="button submit-request" type="submit" disabled={isSubmitting}>
            {isSubmitting ? "Submitting securely..." : "Submit request"}
          </button>
        </section>
      </form>
    </main>
  );
}
