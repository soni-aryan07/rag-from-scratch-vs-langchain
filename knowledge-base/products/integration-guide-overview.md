# Integration Guide — Overview

This document summarizes the primary ways customers connect their existing systems to the NimbusFreight platform. Full technical documentation is available on the NimbusAPI developer portal.

## Common Integration Patterns

1. **ERP Sync** — Customers commonly sync shipment status and inventory data from WareFlow or FreightTrack into their ERP system using NimbusAPI webhooks, avoiding manual re-entry of shipment status.
2. **TMS Integration** — Customers using their own transportation management system (TMS), like HarborLine 3PL, often pull shipment tracking data via the REST API rather than using FreightTrack's native dashboard.
3. **Telematics Hardware Onboarding** — Fleet customers connect existing GPS telematics hardware through one of three supported hardware-vendor integrations; no NimbusFreight-branded hardware is required.
4. **Carrier EDI Onboarding** — For carriers not already in NimbusFreight's 400+ carrier network, the Solutions Engineering team (led by contributors like Thomas Mercier in the EU region) assists with custom EDI mapping during onboarding.

## Typical Implementation Timeline

- Week 1-2: Kickoff call, telematics/EDI connectivity setup
- Week 3-4: Data validation and dashboard configuration
- Week 5+ (Enterprise/WareFlow only): Warehouse-specific configuration, staff training, and phased rollout by location

## Support During Integration

Enterprise customers are assigned a Solutions Engineer for the duration of implementation, in addition to their eventual ongoing Customer Success Manager.
