# Cockroach Janata Party Mutual-Aid Platform

## Product Requirements and Technical Blueprint

**Status:** Approved design specification  
**Version:** 1.0  
**Date:** 2026-07-22  
**Product type:** Civic mutual-aid SaaS and public service portal  
**Initial service area:** Jantar Mantar, New Delhi  
**Primary languages:** Hindi and English  

---

## 1. Executive Summary

Cockroach Janata Party (CJP) is specified as a nonpartisan community mutual-aid initiative. The platform connects people near Jantar Mantar who need essential assistance with members of the public, volunteers, and trusted organizations able to provide it directly.

The product is a verified request marketplace rather than an unrestricted public message board. Beneficiaries or field volunteers submit needs; trained verifiers validate and safely publish them; helpers claim requests and purchase or deliver the required item or service; both parties record fulfillment without exposing sensitive personal information.

### 1.1 Product promise

> See a real, verified need. Help directly. Know that it reached the right person.

### 1.2 Initial assistance categories

- Prepared meals and drinking water
- Train and bus tickets
- Hygiene supplies and clothing
- Basic medical assistance and medicine pickup
- Temporary shelter referrals
- Local transport and mobility support
- Volunteer time and on-ground coordination

### 1.3 Architectural north stars

1. **Ultra-responsive:** primary actions remain usable on low-cost mobile devices and constrained networks.
2. **Sub-second performance:** public discovery pages feel immediate and cache safely.
3. **Global scalability:** the locality model can expand from Jantar Mantar to other verified service zones without redesigning the domain.
4. **Enterprise SEO:** public impact and information content is discoverable; sensitive requests and personal data are never indexed.

### 1.4 Non-goals for release 1

- Electoral campaigning, party membership, political persuasion, or candidate promotion
- Unrestricted cash transfers between strangers
- Public display of beneficiary names, phone numbers, exact sleeping locations, identity documents, or medical details
- Real-time emergency dispatch; the site must direct life-threatening cases to official emergency services
- Open publication of unverified requests
- A social feed, popularity ranking, or public comments on beneficiaries

---

## 2. Product Requirements Document

### 2.1 Problem statement

People gathering or living temporarily around Jantar Mantar can lack reliable access to food, water, onward travel, hygiene items, basic care, and service information. The public often wants to help but cannot establish whether a need is genuine, current, safe, or already fulfilled. Informal coordination through calls and chat groups fragments accountability and exposes vulnerable people.

### 2.2 Primary audiences

#### A. People requesting help

Individuals or families near the active service area who need immediate essentials. Many will use low-cost Android devices, shared phones, limited mobile data, or assistance from a volunteer. The interface must support Hindi, plain language, large touch targets, low reading complexity, resumable forms, and an assisted/offline intake path.

#### B. Individual helpers

Members of the general public who want a clear, bounded way to help. They need trustworthy verification, transparent cost ranges, a safe handoff process, privacy-protected communication, status updates, and proof that the request was completed.

#### C. Field volunteers and verifiers

On-ground operators who create assisted requests, validate needs, prevent duplication, coordinate handoffs, and protect beneficiary dignity. They require a fast mobile queue, audit trail, escalation tools, and limited access to sensitive contact details.

#### D. Partner organizations

NGOs, clinics, shelters, kitchens, transport desks, and vendors that accept referrals or fulfill batches of requests. They require role-scoped access, service-area configuration, and operational exports.

#### E. Coordinators and administrators

Trusted staff responsible for moderation, safety, permissions, fraud response, content, reporting, and service-area operations.

### 2.3 Goals and measurable outcomes

| Goal | Release-1 target |
|---|---:|
| Fast access to help | Median request intake under 4 minutes |
| Verification speed | 80% of eligible urgent requests reviewed within 30 minutes during staffed hours |
| Helper conversion | At least 12% of verified-request detail visits result in a valid claim |
| Fulfillment reliability | At least 85% of accepted claims completed or safely reassigned |
| Privacy protection | Zero public exposure of direct identifiers |
| Accessibility | WCAG 2.2 AA for all critical flows |
| Mobile performance | p75 LCP at or below 1.8 seconds on public pages |
| Trust | Every published request shows verification time, general area, and accountable verifier organization |

### 2.4 Core capabilities and acceptance criteria

#### Capability 1: Submit a need

- A requester can choose self-service or volunteer-assisted intake.
- Required fields are limited to category, item/service, quantity, urgency, general location, preferred language, and safe contact method.
- Exact location, contact data, identity evidence, and medical notes are stored privately.
- The system detects likely duplicates before submission.
- The requester receives a reference code and can check status without creating a password.

#### Capability 2: Verify and publish

- Only authorized verifiers can approve publication.
- Verification records method, verifier, timestamp, expiry, evidence classification, and decision reason.
- Publication creates a redacted public representation.
- Requests automatically expire according to category and urgency.
- Rejection and safety escalation reasons are auditable but not public.

#### Capability 3: Discover and claim a request

- Helpers can browse verified needs by category, urgency, cost band, and service area.
- Public request cards never expose direct identifiers or exact coordinates.
- A signed-in, verified helper can claim one request for a time-boxed reservation.
- The system prevents simultaneous active claims beyond configured limits.
- High-risk categories require coordinator approval before contact is revealed.

#### Capability 4: Coordinate and fulfill safely

- Parties use masked contact or in-platform messages.
- A claim contains handoff instructions, expected completion time, and safety guidance.
- Helper and verifier can upload non-identifying proof.
- A verifier or beneficiary confirms completion through a one-time code or assisted confirmation.
- Disputes, no-shows, and unsafe interactions can be reported and escalated.

#### Capability 5: Demonstrate impact

- Public dashboards show only aggregated, privacy-safe statistics.
- Coordinators can inspect request age, fulfillment, cancellation, fraud, and demand by category.
- Small cohorts are suppressed to prevent re-identification.
- Reports never rank or gamify beneficiaries.

### 2.5 Product policies

- No beneficiary fee.
- No helper access to identity documents.
- No payment-card data stored by CJP.
- No public comments or direct unsolicited contact.
- Sensitive categories use enhanced verification.
- Train tickets are purchased with explicit beneficiary consent and only the minimum identity data required by the authorized booking provider.
- Medical support is limited to logistics and verified referrals; the site does not diagnose or prescribe.
- Emergency banners show local emergency contact guidance and explicitly state that CJP is not an emergency service.

---

## 3. Information Architecture

### 3.1 Nested sitemap

```text
/
├── /needs
│   ├── /needs?category={category}&urgency={urgency}&area={area}
│   └── /needs/{public-request-code}
├── /request-help
│   ├── /request-help/category
│   ├── /request-help/details
│   ├── /request-help/location-contact
│   ├── /request-help/consent
│   └── /request-help/confirmation/{tracking-code}
├── /offer-help
│   ├── /offer-help/how-it-works
│   ├── /offer-help/verify
│   └── /offer-help/preferences
├── /track/{tracking-code}
├── /impact
├── /service-areas
│   └── /service-areas/{area-slug}
├── /resources
│   ├── /resources/{category-slug}
│   └── /resources/{article-slug}
├── /safety
├── /about
│   ├── /about/how-it-works
│   ├── /about/partners
│   ├── /about/transparency
│   └── /about/contact
├── /account
│   ├── /account/claims
│   │   └── /account/claims/{claim-id}
│   ├── /account/messages
│   ├── /account/notifications
│   ├── /account/profile
│   └── /account/security
├── /operations                         [role protected]
│   ├── /operations/intake
│   ├── /operations/verification
│   ├── /operations/requests/{id}
│   ├── /operations/claims
│   ├── /operations/incidents
│   ├── /operations/partners
│   ├── /operations/service-areas
│   ├── /operations/content
│   ├── /operations/reports
│   └── /operations/audit
└── /legal
    ├── /legal/privacy
    ├── /legal/terms
    ├── /legal/community-guidelines
    └── /legal/accessibility
```

### 3.2 Navigation logic

- Persistent primary actions are **Request help** and **Offer help**.
- The public header includes Needs, How it works, Impact, Resources, and language selection.
- Authenticated helpers see My help; verifiers see Operations.
- Requesters track through a short reference code and one-time verification rather than a mandatory account.
- Mobile navigation keeps the two primary actions visible outside the menu.
- Emergency help is always available through a prominent, non-alarming safety link.

### 3.3 Content relationships

- A service area contains public requests, partners, resources, and operational schedules.
- A request belongs to one category and service area and can have multiple verification events and claim attempts.
- A successful claim produces a fulfillment record.
- Resources are tagged by category, language, audience, and service area.
- Impact aggregates completed fulfillments by day, category, and service area after privacy thresholds are satisfied.

---

## 4. User Journey Mapping

### 4.1 Funnel A: Person requests help

```text
Homepage or QR code
→ Select “Request help”
→ Choose self or volunteer-assisted intake
→ Choose a need category
→ Enter minimum details and urgency
→ Provide general location and safe contact preference
→ Review plain-language consent and privacy summary
→ Submit
→ Receive tracking code immediately
→ Verification call or in-person check
→ Approved, clarified, redirected, or safely declined
→ Request published in redacted form
→ Helper claims request
→ Handoff and confirmation
→ Request completed
```

Friction controls:

- One decision per screen on mobile.
- Save locally and resume after connectivity loss.
- No account or password required.
- Hindi/English switch preserves form state.
- Category-specific questions appear only when relevant.
- Duplicate detection offers to update an existing request.
- A volunteer-assisted route handles shared-phone and low-literacy cases.

### 4.2 Funnel B: Member of the public fulfills a need

```text
Search, shared request, or homepage
→ Browse verified requests
→ Filter by what the helper can provide
→ Open a redacted request
→ Review verification, amount, time window, and safety steps
→ Sign in by passkey, email link, or OTP
→ Complete helper verification when required
→ Claim request
→ Receive protected coordination instructions
→ Purchase or deliver the item/service
→ Submit proof and completion code
→ Beneficiary/verifier confirms
→ View impact receipt and optional next need
```

Friction controls:

- Cost band and time commitment shown before sign-in.
- Sign-in occurs only at claim, not browse.
- Claim reservation timer prevents double fulfillment.
- Direct handoff details unlock only after risk checks.
- No public praise counter; completion receipt emphasizes outcome.

### 4.3 Funnel C: Volunteer verifies and publishes a request

```text
Role-protected operations queue
→ Select next request by urgency and age
→ Review duplicate and risk signals
→ Contact requester or conduct assisted verification
→ Record minimum evidence and consent
→ Redact sensitive text using preview
→ Approve, request clarification, merge, redirect, or reject
→ Set public expiry and handoff method
→ Publish
→ Monitor claim and fulfillment SLA
→ Confirm completion or reassign
→ Close with coded outcome
```

Friction controls:

- Keyboard-operable queue and saved filters.
- Side-by-side private/public preview prevents leakage.
- Decision templates reduce inconsistent moderation.
- Sensitive fields are hidden until a verifier explicitly unlocks them.
- Every action creates an immutable audit event.

---

## 5. App Flow: User and System

### 5.1 Request lifecycle

```mermaid
stateDiagram-v2
  [*] --> Draft
  Draft --> Submitted
  Submitted --> VerificationPending
  VerificationPending --> ClarificationRequired
  ClarificationRequired --> VerificationPending
  VerificationPending --> Verified
  VerificationPending --> Redirected
  VerificationPending --> Rejected
  Verified --> Published
  Published --> Reserved
  Reserved --> InProgress
  Reserved --> Published: reservation expires
  InProgress --> FulfillmentReview
  FulfillmentReview --> Completed
  FulfillmentReview --> Disputed
  Disputed --> Completed
  Disputed --> Published: safe reassignment
  Published --> Expired
  Redirected --> [*]
  Rejected --> [*]
  Completed --> [*]
  Expired --> [*]
```

### 5.2 System sequence for a direct fulfillment

```mermaid
sequenceDiagram
  participant R as Requester
  participant API as Platform API
  participant V as Verifier
  participant H as Helper
  participant N as Notification Service
  R->>API: Submit private request
  API->>API: Encrypt PII, check duplicates and risk
  API->>V: Add prioritized verification task
  V->>API: Approve redacted public request
  API->>N: Notify matching helpers
  H->>API: Claim request
  API->>API: Atomic eligibility and reservation check
  API->>R: Send claim status and handoff code
  H->>API: Record delivery and proof
  R->>API: Confirm with one-time code
  API->>API: Close request and update private-safe aggregate
  API->>H: Send impact receipt
```

### 5.3 Failure and recovery rules

- Submission is idempotent; retries do not create duplicate requests.
- Claim creation uses a database transaction and a unique active-claim constraint.
- Expired reservations automatically return requests to Published.
- Failed notifications enter a retry queue and do not roll back the primary action.
- Upload scanning failures quarantine evidence and block publication or completion.
- Connectivity loss preserves unsent intake on the device for 24 hours, encrypted where supported.
- Any safety report freezes contact sharing until a coordinator reviews it.

---

## 6. Data Architecture

### 6.1 Data classification

| Class | Examples | Controls |
|---|---|---|
| Public | Redacted request summary, category, general area, impact totals | CDN-cacheable; indexed only where allowed |
| Internal | Request status, operational notes, partner schedules | Authenticated; role and area scoped |
| Sensitive | Phone, exact location, identity reference, medical logistics | Field-level encryption; just-in-time access; no analytics export |
| Restricted | Identity evidence, incident evidence, abuse reports | Strong encryption; named-role access; short retention; immutable audit |

### 6.2 ERD

```mermaid
erDiagram
  USER ||--o{ USER_ROLE : has
  ROLE ||--o{ USER_ROLE : grants
  USER ||--o| HELPER_PROFILE : owns
  USER ||--o| VOLUNTEER_PROFILE : owns
  SERVICE_AREA ||--o{ REQUEST : contains
  CATEGORY ||--o{ REQUEST : classifies
  REQUESTER ||--o{ REQUEST : submits
  REQUEST ||--o{ VERIFICATION : reviewed_by
  USER ||--o{ VERIFICATION : performs
  REQUEST ||--o{ CLAIM : receives
  USER ||--o{ CLAIM : makes
  CLAIM ||--o| FULFILLMENT : completes
  REQUEST ||--o{ MESSAGE_THREAD : coordinates
  MESSAGE_THREAD ||--o{ MESSAGE : contains
  USER ||--o{ MESSAGE : sends
  REQUEST ||--o{ ATTACHMENT : has
  CLAIM ||--o{ ATTACHMENT : proves
  PARTNER ||--o{ PARTNER_USER : includes
  USER ||--o{ PARTNER_USER : joins
  SERVICE_AREA ||--o{ PARTNER_SERVICE_AREA : served_by
  PARTNER ||--o{ PARTNER_SERVICE_AREA : serves
  REQUEST ||--o{ STATUS_EVENT : records
  USER ||--o{ AUDIT_EVENT : causes
  REQUEST ||--o{ INCIDENT : may_raise
  USER ||--o{ INCIDENT : reports
  USER ||--o{ NOTIFICATION : receives
  CONSENT_RECORD }o--|| REQUESTER : given_by
  RESOURCE_ARTICLE }o--o{ CATEGORY : tagged
```

### 6.3 Core schema models

All primary keys are UUIDv7. Timestamps are UTC. Soft deletion is used only where audit retention requires it; expired sensitive data is cryptographically erased.

#### User

```text
id, status, preferred_language, display_name, email_ciphertext,
phone_ciphertext, email_hash, phone_hash, last_authenticated_at,
risk_level, created_at, updated_at, deleted_at
```

#### Requester

```text
id, user_id nullable, alias, preferred_language, contact_method,
contact_ciphertext, accessibility_needs_ciphertext, created_by_user_id nullable,
created_at, retention_expires_at
```

#### Request

```text
id, public_code, tracking_code_hash, requester_id, service_area_id,
category_id, title_private, description_private_ciphertext,
public_summary, quantity, unit, estimated_cost_min, estimated_cost_max,
currency, urgency, status, handoff_mode, location_precision,
public_location_label, exact_location_ciphertext, needed_by,
verification_expires_at, published_at, fulfilled_at, expires_at,
risk_level, source, version, created_at, updated_at
```

#### Verification

```text
id, request_id, verifier_user_id, method, decision, decision_reason_code,
notes_ciphertext, evidence_level, public_attestation, verified_at,
expires_at, created_at
```

#### Claim

```text
id, request_id, helper_user_id, status, reservation_expires_at,
accepted_at, expected_completion_at, handoff_instructions_ciphertext,
cancellation_reason_code, completed_at, version, created_at, updated_at
```

#### Fulfillment

```text
id, claim_id, confirmation_method, beneficiary_confirmed,
verifier_confirmed, amount_value nullable, currency nullable,
completion_note_redacted, completed_at, disputed_at nullable,
resolved_at nullable, created_at
```

#### ServiceArea

```text
id, name, slug, city, state, country_code, timezone, public_geometry,
private_geometry_ciphertext, status, operating_hours_json,
emergency_copy_json, created_at, updated_at
```

#### Partner

```text
id, legal_name, public_name, type, status, verification_level,
contact_ciphertext, website_url, capabilities_json, created_at, updated_at
```

#### MessageThread and Message

```text
MessageThread: id, request_id, claim_id nullable, status, created_at, closed_at
Message: id, thread_id, sender_user_id, body_ciphertext, moderation_state,
created_at, delivered_at, read_at, deleted_at
```

#### Attachment

```text
id, owner_type, owner_id, storage_key, media_type, size_bytes,
sha256, classification, scan_status, redaction_status, retention_expires_at,
created_by_user_id, created_at
```

#### Incident

```text
id, request_id nullable, claim_id nullable, reporter_user_id,
category, severity, description_ciphertext, status, assigned_to_user_id,
resolution_code, created_at, resolved_at
```

#### AuditEvent

```text
id, actor_user_id nullable, actor_type, action, object_type, object_id,
service_area_id nullable, metadata_redacted_json, request_id_hash,
ip_prefix_hash, created_at
```

### 6.4 Database invariants

- One active public request per deduplication key unless a coordinator overrides.
- At most one active claim per request.
- A request cannot be Published without a non-expired approved Verification.
- Public summaries cannot contain values matching stored contact hashes.
- Only Completed claims can contribute to public impact totals.
- Deactivated users cannot claim, message, verify, or unlock sensitive fields.
- Service-area scope is enforced in authorization and database queries.

### 6.5 Retention

- Public request representation: removed from public access 30 days after closure.
- Standard operational data: 24 months, then anonymized.
- Contact and exact location: 90 days after closure unless incident hold applies.
- Verification evidence: 180 days; restricted incident evidence follows legal need.
- Audit events: 7 years, containing no raw PII.
- Analytics: aggregated and privacy-thresholded; no raw contact identifiers.

---

## 7. API Surface and Integrations

### 7.1 API style

- REST JSON under `/api/v1` for public and transactional operations.
- Internal event bus for state changes and notifications.
- Optional GraphQL read gateway is deferred; REST minimizes initial security and caching complexity.
- OpenAPI 3.1 is generated from FastAPI and versioned with the implementation.

### 7.2 Public and requester endpoints

```text
GET    /api/v1/service-areas
GET    /api/v1/service-areas/{slug}
GET    /api/v1/categories
GET    /api/v1/requests
GET    /api/v1/requests/{public_code}
POST   /api/v1/request-intakes
PATCH  /api/v1/request-intakes/{id}
POST   /api/v1/request-intakes/{id}/submit
POST   /api/v1/request-intakes/{id}/attachments
POST   /api/v1/tracking/session
GET    /api/v1/tracking/{tracking_code}
POST   /api/v1/tracking/{tracking_code}/confirm
POST   /api/v1/tracking/{tracking_code}/cancel
GET    /api/v1/resources
GET    /api/v1/resources/{slug}
GET    /api/v1/impact/summary
```

### 7.3 Helper endpoints

```text
GET    /api/v1/me
PATCH  /api/v1/me
GET    /api/v1/me/helper-profile
PUT    /api/v1/me/helper-profile
POST   /api/v1/requests/{public_code}/claims
GET    /api/v1/me/claims
GET    /api/v1/me/claims/{claim_id}
POST   /api/v1/me/claims/{claim_id}/cancel
POST   /api/v1/me/claims/{claim_id}/start
POST   /api/v1/me/claims/{claim_id}/proof
POST   /api/v1/me/claims/{claim_id}/complete
GET    /api/v1/me/threads
GET    /api/v1/me/threads/{thread_id}/messages
POST   /api/v1/me/threads/{thread_id}/messages
POST   /api/v1/me/incidents
GET    /api/v1/me/notifications
POST   /api/v1/me/notifications/{id}/read
```

### 7.4 Operations endpoints

```text
GET    /api/v1/ops/queue
GET    /api/v1/ops/requests/{id}
POST   /api/v1/ops/requests/{id}/lock
POST   /api/v1/ops/requests/{id}/verification
POST   /api/v1/ops/requests/{id}/publish
POST   /api/v1/ops/requests/{id}/clarification
POST   /api/v1/ops/requests/{id}/merge
POST   /api/v1/ops/requests/{id}/redirect
POST   /api/v1/ops/requests/{id}/reject
POST   /api/v1/ops/requests/{id}/expire
POST   /api/v1/ops/claims/{id}/reassign
POST   /api/v1/ops/claims/{id}/confirm
GET    /api/v1/ops/incidents
PATCH  /api/v1/ops/incidents/{id}
GET    /api/v1/ops/reports/operations
GET    /api/v1/ops/audit
```

### 7.5 Authentication and authorization

- Public browse is anonymous and rate limited.
- Helpers authenticate with passkeys as the preferred method; email magic links or phone OTP are recovery options.
- Requesters can track using a high-entropy reference plus OTP without creating an account.
- Staff and partners require phishing-resistant passkeys and step-up authentication for sensitive access.
- OAuth 2.1/OpenID Connect is used between the frontend and identity provider.
- Short-lived access tokens stay in secure, HTTP-only, SameSite cookies; refresh-token rotation and reuse detection are mandatory.
- Authorization uses RBAC plus service-area and object-level attributes.
- Sensitive field access requires explicit purpose selection, recent authentication, and an audit event.
- Administrative sessions expire after 30 minutes of inactivity.

### 7.6 Security controls

- TLS 1.3 at the edge and encrypted service-to-service traffic.
- AES-256-GCM field encryption with envelope keys managed by a cloud KMS.
- Argon2id for any stored secret verifier; deterministic keyed hashes only for lookup/deduplication.
- OWASP ASVS Level 2 baseline, Level 3 controls for restricted data paths.
- Per-IP, device, account, and action rate limits; proof-of-work or managed challenge on abusive anonymous flows.
- Content Security Policy, HSTS, Referrer-Policy, Permissions-Policy, and origin checks.
- Strict upload type, size, malware, metadata-stripping, and redaction pipeline.
- Idempotency keys for submissions, claims, and completion calls.
- Signed webhooks with replay protection.
- Automated dependency, container, secret, and infrastructure scanning.
- Quarterly access review and incident-response exercises.

### 7.7 External integrations

| Capability | Recommended integration | Boundary |
|---|---|---|
| Identity | Auth0, Clerk, or self-hosted Keycloak | OIDC; no beneficiary account required |
| SMS/OTP | Twilio or approved Indian DLT-compliant provider | Consent, templates, delivery receipts |
| Email | Postmark or AWS SES | Transactional only |
| Masked calling | Exotel or equivalent | Only for active claims |
| Maps/geocoding | Mapbox or Google Maps | Send coarse location by default |
| Object storage | S3-compatible storage | Private buckets and signed URLs |
| Malware scanning | Cloud-native scanner or isolated ClamAV service | Quarantine before use |
| Monitoring | OpenTelemetry with Sentry and Grafana | PII scrubbed at source |
| Analytics | Plausible or privacy-configured PostHog | No sensitive events or session replay in private flows |
| Train tickets | Authorized travel partner/deep-link workflow | Phase 2; no credential scraping or stored payment card |
| Payments | Regulated payment gateway | Phase 2 only after legal review; platform stores no card data |

---

## 8. Component System

All components support keyboard navigation, visible focus, 200% zoom, RTL-safe layout primitives where practical, English/Hindi expansion, reduced motion, and WCAG 2.2 AA contrast.

| # | Component | Purpose and states | Accessibility contract |
|---:|---|---|---|
| 1 | GlobalHeader | Brand, nav, language, account; default/scrolled/menu-open | Semantic `header/nav`; skip link; focus return |
| 2 | MobileActionDock | Persistent Request/Offer actions; default/hidden-on-input | 44×44 px targets; safe-area support |
| 3 | Footer | Trust, legal, emergency, partners | Landmark and descriptive link labels |
| 4 | LanguageSwitcher | English/Hindi; current/loading/error | Announces language change; preserves context |
| 5 | PrimaryButton | Main action; default/hover/focus/loading/disabled | Native button; text loading state |
| 6 | SecondaryButton | Supporting action; same states | Contrast independent of border alone |
| 7 | IconButton | Compact controls | Required accessible name and tooltip |
| 8 | TextLink | Inline/navigation link | Underlined or otherwise non-color cue |
| 9 | EmergencyBanner | Emergency-service redirection; expanded/dismissed | `role=status`; never traps focus |
| 10 | TrustStrip | Verification and privacy assurances | Plain text; no icon-only meaning |
| 11 | HeroNeedFinder | Primary discovery and actions | Logical heading; no auto-focus |
| 12 | NeedCard | Redacted request summary; open/reserved/urgent/expiring | Article label; status read in text |
| 13 | NeedGrid | Responsive result collection; loading/empty/error | List semantics and stable reading order |
| 14 | NeedFilterBar | Category, urgency, area, cost | Field labels; clear-all; URL state |
| 15 | FilterSheet | Mobile filtering; closed/open/applying | Modal focus trap and return |
| 16 | SearchField | Resource/need keyword search | Search landmark; clear control label |
| 17 | CategoryChip | Select/filter category; selected/unselected/disabled | Button semantics and `aria-pressed` |
| 18 | UrgencyBadge | Routine/soon/urgent | Text plus color; never animation-only |
| 19 | VerificationBadge | Verification status and time | Tooltip accessible on focus and touch |
| 20 | ProgressStepper | Intake and claim progress | Current step with `aria-current=step` |
| 21 | FormField | Label, input, help, error | Programmatic label/error association |
| 22 | TextArea | Context input and count | Count announced near limit only |
| 23 | QuantityInput | Amount and unit | Separate labels; numeric keyboard |
| 24 | LocationSelector | General area and private precision | Explains public/private location |
| 25 | ContactPreference | SMS/call/WhatsApp/volunteer | Grouped radio semantics |
| 26 | ConsentPanel | Layered consent summary | No prechecked consent; printable copy |
| 27 | FileUploader | Evidence upload; idle/progress/error/quarantined | Keyboard browse; constraints in text |
| 28 | ReviewSummary | Pre-submit review and edit links | Section headings and error anchor |
| 29 | TrackingCodeCard | Reference display, copy, print | Copy confirmation in live region |
| 30 | StatusTimeline | Request/claim history | Ordered list; exact text status |
| 31 | ClaimPanel | Eligibility, reserve, cancel, expiry | Timer not sole cue; extension warning |
| 32 | ReservationTimer | Time remaining | Low-frequency announcements; pause-safe |
| 33 | HandoffCard | Protected location/contact instructions | Privacy warning; reauth for reveal |
| 34 | MessageThread | Protected coordination | Message grouping, timestamps, send status |
| 35 | CompletionCodeInput | One-time confirmation | Paste support; clear error recovery |
| 36 | ProofUpload | Fulfillment evidence | Redaction notice; no required faces |
| 37 | ImpactReceipt | Private helper completion summary | Share excludes beneficiary data |
| 38 | ImpactMetric | Aggregated outcomes | Full text alternatives to charts |
| 39 | ImpactChart | Trend/category visualization | Table equivalent and accessible legend |
| 40 | ResourceCard | Service information | Locale and last-reviewed date |
| 41 | PartnerCard | Verified organization details | Verification claim explained in text |
| 42 | FAQAccordion | Progressive disclosure | Native button; `aria-expanded` |
| 43 | Toast | Non-blocking feedback | Polite live region; persistent errors elsewhere |
| 44 | InlineAlert | Error/warning/success information | Correct role; icon not sole indicator |
| 45 | ModalDialog | Confirmation and sensitive disclosure | Labelled dialog, trap, Escape, focus return |
| 46 | EmptyState | No results or work queue | Actionable explanation, not decorative only |
| 47 | Skeleton | Layout-stable loading | Hidden from assistive tech; reduced motion |
| 48 | DataTable | Operations queue | Caption, sortable headers, mobile alternative |
| 49 | QueueFilters | Ops SLA, category, area | Keyboard grouping; URL persistence |
| 50 | PublicPrivatePreview | Redaction review | Clearly labelled panes and change summary |
| 51 | AuditTimeline | Immutable operational events | Chronological list and actor labels |
| 52 | IncidentPanel | Report and triage safety issue | Severity not color-only; confirmation path |

### 8.1 Design tokens

- **Color:** warm cream surface, charcoal text, deep green trust/actions, saffron accent, red reserved for safety/error.
- **Typography:** system-first sans serif with Devanagari coverage; `Noto Sans`/`Noto Sans Devanagari` as web fallback.
- **Spacing:** 4 px base; primary rhythm 8/12/16/24/32/48/64.
- **Radii:** 10 px controls, 16 px cards, 24 px feature panels.
- **Elevation:** maximum three shadow levels; borders define most hierarchy.
- **Motion:** 120–220 ms; no essential information depends on motion.
- **Touch:** minimum 44×44 px, preferred 48 px for critical mobile actions.

---

## 9. Page Blueprints

### 9.1 Homepage

1. Compact trust-led header with language switch.
2. Hero: “A real need. A direct way to help.” with Request help and See verified needs.
3. Live but privacy-safe service strip: open verified needs, fulfilled this week, active volunteers.
4. Category shortcuts optimized for thumb reach.
5. Three-step explanation: request, verify, fulfill.
6. Selected urgent requests, server-rendered and cached.
7. Safety and privacy explainer.
8. Impact evidence and partner strip.
9. Resources and footer.

Performance assets: no hero video; critical text and actions are HTML; one optimized contextual image at most; icons from the component library.

### 9.2 Needs listing

1. Heading and service-area context.
2. Filter bar with URL-backed state.
3. Result count and active filter summary.
4. Need-card grid with pagination or “show more,” not infinite scroll.
5. Empty and error recovery.
6. Sticky mobile filter/action dock.

Performance assets: cache public API response; reserve card dimensions; avoid client-only rendering.

### 9.3 Need detail

1. Verification, urgency, and current status.
2. Plain-language need summary and general area.
3. What is needed, cost band, quantity, and time window.
4. Privacy-safe context.
5. Claim panel and safety expectations.
6. Similar verified needs.
7. Structured FAQ for fulfillment questions.

### 9.4 Request-help wizard

1. Emergency boundary notice.
2. Progress indicator and language switch.
3. One primary question per step.
4. Category-driven fields.
5. General/private location distinction.
6. Contact preference and consent.
7. Review page showing exactly what becomes public.
8. Confirmation with printable/copyable tracking code.

The route uses a small client island for form state; shell, guidance, and validation messages remain server rendered.

### 9.5 Track request

1. Tracking-code entry and OTP verification.
2. Status timeline.
3. Clarification request when present.
4. Claim/handoff status without helper personal data.
5. Confirm, cancel, or report problem actions.
6. Resource referrals if expired or redirected.

### 9.6 Offer-help landing and onboarding

1. Clear description of direct fulfillment.
2. What helpers can expect and what is prohibited.
3. Category and availability preferences.
4. Identity/trust requirements scaled by risk.
5. Safety acknowledgement.
6. Completion and matching-needs recommendations.

### 9.7 Helper account

1. Active claims first.
2. Time-sensitive next actions.
3. Protected message threads.
4. Completed impact receipts.
5. Preferences, notifications, and security settings.

### 9.8 Impact page

1. Outcome headline with measurement period.
2. Aggregated metrics.
3. Category and time trends with accessible tables.
4. Methodology, verification definitions, and privacy thresholds.
5. Partner acknowledgements.
6. Downloadable public report with no personal data.

### 9.9 Resource and service-area pages

1. Location or category context.
2. Reviewed service information.
3. Eligibility, hours, access instructions, and last-reviewed date.
4. Related verified partners.
5. Report outdated information.

### 9.10 Operations dashboard

1. SLA summary and urgent alerts.
2. Verification queue with saved filters.
3. Side-by-side private/public request view.
4. Decision controls and reason codes.
5. Claim exceptions and incident queue.
6. Audit history.

Operations assets are loaded only after authorization; restricted values never appear in server logs or client analytics.

### 9.11 About, safety, transparency, and legal templates

These content-led templates share a readable 720 px measure, table of contents, last-reviewed date, contact/escalation path, and localized versions. Transparency includes governance, verification methodology, funding disclosures, data practices, and incident-reporting channels.

---

## 10. Recommended Tech Stack

### 10.1 Production stack

| Layer | Recommendation | Rationale |
|---|---|---|
| Web | Next.js 16+ with TypeScript, React Server Components | Strong SEO, streaming, caching, mature ecosystem |
| UI | Tailwind CSS plus Radix primitives or React Aria | Accessible primitives with explicit design tokens |
| Forms | React Hook Form and Zod | Shared validation and low client overhead |
| Python API | FastAPI on Python 3.13 | Typed async APIs, OpenAPI, operational clarity |
| Domain layer | SQLAlchemy 2, Pydantic 2, Alembic | Explicit models and controlled migrations |
| Database | PostgreSQL 17 with PostGIS | Transactions, auditability, locality queries |
| Cache/queue | Redis 7 and Celery or Dramatiq | Rate limits, reservations, retries, background jobs |
| Search | PostgreSQL full-text initially; OpenSearch only at scale | Avoid premature operational overhead |
| CMS | Sanity or Directus for public resources and legal content | Localized structured content and review workflows |
| Storage | S3-compatible private object storage | Signed access, lifecycle policies, scanning pipeline |
| Identity | OIDC provider with passkeys and OTP | Standards-based, strong staff security |
| Edge | Cloudflare CDN/WAF/DNS | Global caching, security, bot and rate controls |
| API hosting | AWS ECS Fargate or Google Cloud Run | Managed containers and regional scaling |
| Observability | OpenTelemetry, Sentry, Prometheus/Grafana | Traces, errors, SLOs with PII scrubbing |
| Infrastructure | Terraform | Repeatable environments and policy review |

### 10.2 Repository structure

```text
apps/
├── web/                  Next.js application
└── api/                  FastAPI application
packages/
├── design-system/        tokens and UI components
├── contracts/            generated API client and shared schemas
└── config/               lint, test, formatting configuration
infra/
├── terraform/
└── policies/
docs/
├── architecture/
├── runbooks/
└── product/
```

### 10.3 CI/CD

1. Pull request: formatting, type checks, lint, unit tests, schema compatibility, accessibility tests, dependency and secret scanning.
2. Preview: isolated web and API environment with synthetic, non-sensitive data.
3. Merge: build signed images and produce SBOM/provenance.
4. Staging: migrations, integration tests, contract tests, smoke tests, and security headers.
5. Production: approval-gated progressive deployment, backward-compatible migration, health checks, and automatic rollback.
6. Post-deploy: synthetic request/browse/claim checks and SLO verification.

---

## 11. Performance and SEO Framework

### 11.1 Performance budgets

| Metric | Public p75 target | Private/ops p75 target |
|---|---:|---:|
| LCP | ≤ 1.8 s | ≤ 2.5 s |
| INP | ≤ 150 ms | ≤ 200 ms |
| CLS | ≤ 0.05 | ≤ 0.08 |
| TTFB | ≤ 500 ms | ≤ 800 ms |
| Critical JS on homepage | ≤ 100 KB gzip | Not applicable |
| Total initial transfer | ≤ 500 KB | ≤ 800 KB |
| API read p95 | ≤ 250 ms cached / 500 ms uncached | ≤ 700 ms |
| API write p95 | ≤ 800 ms | ≤ 1 s |

### 11.2 Delivery rules

- Static generation or safe incremental regeneration for content pages.
- Edge caching for public, redacted request lists with short freshness and tag invalidation.
- No caching of tracking, account, operations, or any sensitive response.
- Server-render first viewport; hydrate only filters, forms, messages, and claim controls.
- Self-host subsetted variable fonts or use a system-first stack.
- AVIF/WebP responsive images with explicit dimensions and lazy loading below the fold.
- Preload only the actual LCP asset; no third-party scripts in the critical path.
- Performance budgets block release regressions.

### 11.3 URL conventions

- Lowercase, hyphenated, human-readable paths.
- Stable opaque public request codes, never sequential database IDs.
- Filters use canonicalized query parameters in fixed order.
- English is the default path; Hindi uses `/hi/...` with reciprocal `hreflang`.
- Closed request pages return a useful archived state for 30 days, then `410 Gone` if no enduring public value remains.
- Tracking, account, operations, and claim routes use `noindex, nofollow` and are excluded from sitemaps.

### 11.4 Metadata and technical SEO

- Unique title, description, canonical, Open Graph, and social preview for every indexable template.
- XML sitemap split by content type and language.
- Robots rules explicitly block private route families.
- Correct headings, landmarks, breadcrumbs, and link text.
- Content pages include authoring organization and last-reviewed date.
- Public request detail pages are `noindex` by default to reduce exposure; stable category, service-area, resource, impact, and informational pages drive discovery.

### 11.5 JSON-LD strategy

| Template | Schema types |
|---|---|
| Homepage | `Organization`, `WebSite`, `SearchAction` |
| About/contact | `NGO` or `Organization`, `ContactPoint` after legal identity confirmation |
| Service area | `Service`, `Place`, `BreadcrumbList` |
| Resource article | `Article`, `BreadcrumbList` |
| FAQ section | `FAQPage` only for visible, non-promotional content |
| Partner directory | `ItemList`; partner `Organization` only when verified |
| Impact report | `Report`, `Dataset` when downloadable data exists |
| Need category | `CollectionPage`, `ItemList`, `BreadcrumbList` |

No schema claims donations, ratings, political-party status, medical authority, or emergency services. Structured data contains no beneficiary information.

---

## 12. Reliability, Privacy, and Operations

### 12.1 Service objectives

- Public discovery availability: 99.95% monthly.
- Intake and tracking availability: 99.9% monthly.
- Operations availability: 99.9% monthly.
- Recovery point objective: 5 minutes for transactional data.
- Recovery time objective: 60 minutes for regional failure.
- Notification delivery is asynchronous and never a sole source of truth.

### 12.2 Abuse and fraud controls

- Duplicate request detection using privacy-preserving contact, device, time, category, and location signals.
- Progressive helper verification based on assistance value and risk.
- Claim limits and cooling-off periods for suspicious behavior.
- Staff review for identity documents, medical items, travel, minors, or elevated-value needs.
- Case notes use controlled reason codes plus restricted narrative.
- Clear appeal and correction route.
- Red-team exercises for scraping, harassment, re-identification, coercion, and fake fulfillment.

### 12.3 Responsible launch gate

Production launch requires:

- Confirmed legal entity and data controller.
- Named safeguarding lead and escalation rota.
- Verified on-ground operating partner.
- Privacy notice and consent text reviewed for India operations.
- Vendor data-processing agreements.
- Train-ticket and payment flows reviewed by counsel and providers.
- Incident, breach, vulnerable-adult, and child-safeguarding runbooks.
- Accessibility audit with Hindi screen-reader testing.

---

## 13. Implementation Plan

### Phase 0: Governance and service design — 2 weeks

- Confirm entity, operating partner, safeguarding ownership, service hours, verification methods, and category policies.
- Conduct field interviews with requesters, volunteers, and helpers.
- Finalize Hindi terminology, consent, safety, and escalation copy.
- Produce threat model and data-protection impact assessment.

Exit: operating model and legal/safety gates approved.

### Phase 1: Public prototype — 2 weeks

- Build responsive homepage, needs listing/detail, request-help prototype, impact, resources, safety, and about pages.
- Implement design tokens and the core 30-component subset.
- Use representative synthetic data only.
- Validate Figma Make design-to-code behavior, mobile layout, and accessibility.

Exit: stakeholder-approved interactive prototype and content hierarchy.

### Phase 2: Secure MVP — 5 weeks

- Establish monorepo, environments, CI/CD, FastAPI, PostgreSQL, Redis, identity, and storage.
- Implement intake, tracking, verification, publication, browse, claim, completion, notifications, audit, and basic incident workflows.
- Add English/Hindi localization and privacy-safe analytics.
- Complete unit, integration, contract, accessibility, and security tests.

Exit: staffed pilot can complete end-to-end fulfillments with full audit trail.

### Phase 3: Controlled Jantar Mantar pilot — 3 weeks

- Enroll trained verifiers and a limited helper cohort.
- Run with restricted categories and no cash transfers.
- Measure request time, verification SLA, abandonment, claim expiry, fulfillment, disputes, and safety issues.
- Conduct weekly privacy and abuse review.

Exit: success metrics and safeguarding thresholds achieved for four consecutive operating weeks.

### Phase 4: Public launch and resilience — 3 weeks

- Open verified needs to public helpers.
- Add partner operations, impact methodology, load testing, disaster recovery, on-call, and public status communication.
- Run external penetration and accessibility testing.

Exit: production SLOs, security, accessibility, and operations sign-off.

### Phase 5: Expansion — after evidence

- Add authorized train-ticket fulfillment integration.
- Evaluate regulated non-cash vouchers or payments.
- Add new service areas through configuration and partner verification.
- Add PWA offline assisted intake only if field data demonstrates need.

### 13.1 Testing strategy

- **Unit:** state transitions, authorization policies, redaction, expiry, deduplication, cost and impact aggregation.
- **Property:** no illegal request-state transitions; no sensitive field in public serializers.
- **Integration:** identity, database constraints, object quarantine, notifications, idempotency, and retry behavior.
- **Contract:** OpenAPI compatibility between web and API.
- **End to end:** request, verify, claim, coordinate, complete, dispute, expire, and track flows.
- **Accessibility:** automated checks plus keyboard, screen reader, 200% zoom, Hindi, reduced motion, and low-vision testing.
- **Security:** SAST, DAST, dependency, container, infrastructure, secret, authorization, upload, and rate-limit tests.
- **Resilience:** queue delay, SMS failure, cache outage, database failover, duplicate submission, and expired reservation tests.

### 13.2 Definition of done

A feature is complete only when it has:

- Approved English and Hindi content.
- WCAG 2.2 AA behavior for all states.
- Authorization and public/private data tests.
- Telemetry without PII.
- Loading, empty, offline, timeout, conflict, and error states.
- Updated API contract, data retention, operational runbook, and audit coverage.
- Performance within the stated budget.

---

## 14. Figma Make Handoff Contract

- Use the sitemap routes and page blueprints as frame names.
- Use component names from Section 8 without synonyms.
- Build desktop at 1440 px and mobile at 390 px; validate intermediate widths at 768 px and 1024 px.
- Bind all styles to named design tokens; do not use arbitrary local colors or spacing.
- Create variants for every state listed in the component table.
- Use realistic synthetic content in English and Hindi.
- Annotate private, role-protected, `noindex`, and cache-sensitive regions.
- Preserve source order across breakpoints.
- Prototype the three critical journeys and all failure/recovery states.
- Do not use real beneficiary names, photographs, phone numbers, identity documents, or exact locations.
- The first design-to-code target is Phase 1, not the full operations backend.

---

## 15. Decisions and Assumptions

1. CJP is treated as a nonpartisan community mutual-aid initiative, not an electoral party.
2. Direct assistance means goods, services, tickets, referrals, or volunteer time in release 1; direct cash is excluded.
3. Jantar Mantar is the initial service area, with expansion modeled but not implemented prematurely.
4. Requesters do not need accounts; helpers and staff do.
5. Verification precedes publication.
6. Public request pages are privacy-first and generally not search-indexed.
7. The frontend is Next.js; the production backend is Python FastAPI.
8. A demonstrable website prototype may use synthetic data, but production activation depends on the launch gates in Section 12.3.

These decisions are internally consistent with the approved verified direct-help marketplace approach and contain no unresolved implementation placeholders.
