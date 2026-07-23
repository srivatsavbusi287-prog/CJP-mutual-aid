"use client";

import { useDeferredValue, useEffect, useState } from "react";
import { HelpOfferForm } from "@/components/help-offer-form";
import { NeedCard } from "@/components/need-card";
import { getPublicNeeds } from "@/lib/api";
import type { PublicNeed } from "@/lib/types";

export default function NeedsPage() {
  const [needs, setNeeds] = useState<PublicNeed[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState("");
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("all");
  const [urgency, setUrgency] = useState("all");
  const [selectedNeed, setSelectedNeed] = useState<PublicNeed | null>(null);
  const deferredSearch = useDeferredValue(search.trim().toLowerCase());

  useEffect(() => {
    const controller = new AbortController();
    getPublicNeeds(controller.signal)
      .then(setNeeds)
      .catch((error: unknown) => {
        if (!(error instanceof DOMException && error.name === "AbortError")) {
          setLoadError("Verified needs are temporarily unavailable. Please try again shortly.");
        }
      })
      .finally(() => setIsLoading(false));
    return () => controller.abort();
  }, []);

  const filteredNeeds = needs.filter((need) => {
    const matchesSearch =
      !deferredSearch ||
      `${need.summary} ${need.description} ${need.area} ${need.category}`
        .toLowerCase()
        .includes(deferredSearch);
    const matchesCategory = category === "all" || need.category === category;
    const matchesUrgency = urgency === "all" || need.urgency === urgency;

    return matchesSearch && matchesCategory && matchesUrgency;
  });

  function chooseNeed(need: PublicNeed) {
    setSelectedNeed(need);
    requestAnimationFrame(() => {
      document.getElementById("offer-form")?.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  }

  return (
    <main className="shell">
      <section className="panel offer-hero">
        <div>
          <div className="eyebrow">Offer Help</div>
          <h1 className="offer-title">Turn care into practical support</h1>
          <p className="muted offer-intro">
            Browse verified, privacy-safe requests and tell a CJP coordinator
            how you can help. Exact locations remain protected until a safe
            handoff is approved.
          </p>
        </div>
        <div className="offer-snapshot" aria-label="Current needs snapshot">
          <div><strong>{needs.length}</strong><span>verified needs</span></div>
          <div><strong>{needs.filter((need) => need.urgency === "Urgent").length}</strong><span>urgent today</span></div>
        </div>
      </section>

      <section className="panel filter-panel" aria-label="Filter verified needs">
        <label className="filter-search">
          <span>Search needs</span>
          <input
            type="search"
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Meals, travel, hygiene..."
          />
        </label>
        <label className="filter-field">
          <span>Category</span>
          <select value={category} onChange={(event) => setCategory(event.target.value)}>
            <option value="all">All categories</option>
            {[...new Set(needs.map((need) => need.category))].map((item) => (
              <option value={item} key={item}>{item}</option>
            ))}
          </select>
        </label>
        <label className="filter-field">
          <span>Urgency</span>
          <select value={urgency} onChange={(event) => setUrgency(event.target.value)}>
            <option value="all">Any urgency</option>
            <option value="Urgent">Urgent</option>
            <option value="Soon">Soon</option>
            <option value="Routine">Routine</option>
          </select>
        </label>
      </section>

      <div className="results-heading">
        <div>
          <div className="eyebrow">Verified Needs</div>
          <h2>
            {isLoading
              ? "Loading verified requests..."
              : `${filteredNeeds.length} ${filteredNeeds.length === 1 ? "request" : "requests"} available`}
          </h2>
        </div>
        <span className="privacy-inline">Public details are redacted</span>
      </div>

      {loadError ? (
        <section className="panel empty-results" role="alert">
          <h2>Request service unavailable</h2>
          <p className="muted">{loadError}</p>
          <button className="button-secondary button-control" type="button" onClick={() => window.location.reload()}>
            Try again
          </button>
        </section>
      ) : filteredNeeds.length ? (
        <section className="card-grid offer-card-grid" aria-label="Verified requests">
          {filteredNeeds.map((need) => (
            <NeedCard key={need.publicCode} need={need} onOffer={chooseNeed} />
          ))}
        </section>
      ) : !isLoading ? (
        <section className="panel empty-results">
          <h2>No matching needs</h2>
          <p className="muted">Try clearing a filter or searching for another category.</p>
          <button className="button-secondary button-control" type="button" onClick={() => {
            setSearch("");
            setCategory("all");
            setUrgency("all");
          }}>Clear filters</button>
        </section>
      ) : null}

      {selectedNeed ? (
        <HelpOfferForm
          key={selectedNeed.publicCode}
          need={selectedNeed}
          initiallyOpen
          onClose={() => setSelectedNeed(null)}
        />
      ) : null}
    </main>
  );
}
