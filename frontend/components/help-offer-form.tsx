"use client";

import { FormEvent, useRef, useState } from "react";
import { apiUrl } from "@/lib/api";
import type { PublicNeed } from "@/lib/types";

const supportOptions = [
  { value: "fund", label: "Fund this need", detail: "Cover some or all of the estimated cost" },
  { value: "supplies", label: "Provide supplies", detail: "Offer the requested items directly" },
  { value: "delivery", label: "Help deliver", detail: "Support a coordinator-approved handoff" },
  { value: "volunteer", label: "Volunteer time", detail: "Help with coordination or logistics" },
];

export function HelpOfferForm({
  need,
  initiallyOpen = false,
  onClose,
}: {
  need: PublicNeed;
  initiallyOpen?: boolean;
  onClose?: () => void;
}) {
  const [isOpen, setIsOpen] = useState(initiallyOpen);
  const [referenceCode, setReferenceCode] = useState("");
  const [notificationStatus, setNotificationStatus] = useState("");
  const [submitError, setSubmitError] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const idempotencyKey = useRef<string | null>(null);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;

    if (!form.reportValidity()) {
      return;
    }

    const formData = new FormData(form);
    setIsSubmitting(true);
    setSubmitError("");
    idempotencyKey.current ??= crypto.randomUUID();

    try {
      const response = await fetch(
        apiUrl("/offers"),
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Idempotency-Key": idempotencyKey.current,
          },
          body: JSON.stringify({
            public_code: need.publicCode,
            support_type: formData.get("supportType"),
            name: formData.get("name"),
            email: formData.get("email"),
            instagram_id: formData.get("instagramId"),
            message: formData.get("message"),
            consent: formData.get("consent") === "on",
          }),
        },
      );

      if (!response.ok) {
        throw new Error("The offer could not be submitted.");
      }

      const receipt = (await response.json()) as {
        reference_code: string;
        notification_status: "queued" | "sent" | "failed" | "not-available";
      };
      setReferenceCode(receipt.reference_code);
      setNotificationStatus(receipt.notification_status);
      idempotencyKey.current = null;
    } catch {
      setSubmitError(
        "We could not reach the offer service. Please check that the backend is running and try again.",
      );
    } finally {
      setIsSubmitting(false);
    }
  }

  function closeForm() {
    if (onClose) {
      onClose();
    } else {
      setIsOpen(false);
    }
  }

  if (!isOpen) {
    return (
      <section className="panel detail-offer-cta" id="offer-form">
        <div>
          <div className="eyebrow">Ready to help?</div>
          <h2>Support this verified need</h2>
          <p className="muted">
            Tell a coordinator how you can help. Protected handoff information
            is shared only after review.
          </p>
        </div>
        <button className="button detail-help-button" type="button" onClick={() => setIsOpen(true)}>
          I can help
        </button>
      </section>
    );
  }

  return (
    <section className="panel offer-form-panel" id="offer-form">
      {referenceCode ? (
        <div className="offer-confirmation" aria-live="polite">
          <div className="confirmation-mark" aria-hidden="true">&check;</div>
          <div>
            <div className="eyebrow">Offer received</div>
            <h2>Thank you for stepping forward</h2>
            {notificationStatus === "not-available" ? (
              <p className="muted">
                This demonstration need is not linked to a requester email.
                Your offer is saved for coordinator review. Keep your reference code.
              </p>
            ) : (
              <p className="muted">
                The requester will receive your name, email address, support
                choice, Instagram ID if provided, and message. Keep your
                reference code.
              </p>
            )}
            <div className="tracking-code">
              <span>Offer reference</span>
              <strong>{referenceCode}</strong>
            </div>
          </div>
        </div>
      ) : (
        <form onSubmit={handleSubmit}>
          <div className="offer-form-header">
            <div>
              <div className="eyebrow">Selected request</div>
              <h2>{need.summary}</h2>
              <p className="muted">{need.publicCode} &middot; {need.area}</p>
            </div>
            <button className="close-offer" type="button" onClick={closeForm} aria-label="Close offer form">&times;</button>
          </div>

          <fieldset className="support-options">
            <legend>How would you like to help?</legend>
            {supportOptions.map((option) => (
              <label className="support-option" key={option.value}>
                <input type="radio" name="supportType" value={option.value} required />
                <span><strong>{option.label}</strong><small>{option.detail}</small></span>
              </label>
            ))}
          </fieldset>

          <div className="form-grid offer-contact-grid">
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
              <span>Message for the requester <small>Optional</small></span>
              <textarea name="message" rows={3} maxLength={500} placeholder="Availability, amount, supplies, or transport details" />
            </label>
          </div>

          <div className="offer-submit-row">
            <div>
              <label className="consent-row">
                <input name="consent" type="checkbox" required />
                <span>
                  I consent to CJP Mutual-Aid sending my name, email address,
                  Instagram ID if provided, support choice, and message to the
                  requester for this need. The requester&apos;s private contact
                  details will not be shown to me.
                </span>
              </label>
              {submitError ? <p className="form-error" role="alert">{submitError}</p> : null}
            </div>
            <button className="button submit-request" type="submit" disabled={isSubmitting}>
              {isSubmitting ? "Submitting securely..." : "Send offer"}
            </button>
          </div>
        </form>
      )}
    </section>
  );
}
