# Product Release Notes — 2024–2025

## FreightTrack

**v4.2 (March 2024)** — Introduced configurable temperature-excursion alerting for cold-chain shipments, generalizing a feature originally custom-built for Coastal Produce Distributors.

**v4.5 (September 2024)** — Reduced average ETA prediction error from 18 minutes to 12 minutes following a retrain of the underlying gradient-boosted model with an expanded weather-data feed.

**v4.6 (January 2025)** — Added support for multimodal shipments that include a port or rail leg, allowing FreightTrack to display estimated port-arrival windows alongside over-the-road tracking.

## RouteOptix

**v3.0 (June 2024)** — Rebuilt the load-balancing algorithm to account for driver-specific preferences and seniority-based route assignment rules, requested by several unionized fleet customers.

**v3.1 (November 2024)** — Added dynamic re-routing triggers based on live weather alerts, not just traffic conditions.

## WareFlow

**v2.3 (April 2024)** — Introduced self-service dock scheduling for carriers, reducing average dock wait times reported by pilot customers by approximately 25%.

**v2.5 (October 2024)** — Added cycle-counting variance reporting with configurable audit thresholds.

## NimbusAPI

**v1.2 (February 2024)** — Added a Java SDK, in addition to the existing Python and JavaScript/TypeScript SDKs.

**v1.4 (August 2024)** — Increased default Enterprise-tier rate limits from 5,000 to 10,000 requests/minute following customer feedback that the prior limit was frequently hit during batch-sync jobs.

## FleetGuard

**v1.1 (May 2024)** — Improved fatigue-detection model precision, reducing false-positive alert rate by roughly 40% based on internal validation against a labeled dataset from three pilot fleets.

**v1.3 (December 2024)** — Added incident-reconstruction export formatted for direct submission to common commercial auto insurance claims workflows.
