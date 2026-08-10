# Technical Architecture Overview

This document provides a high-level overview of the NimbusFreight platform architecture, intended for internal reference and for Solutions Engineers responding to customer technical due-diligence questions.

## Data Ingestion Layer

NimbusFreight ingests location and status data from three primary sources:
1. GPS telematics hardware, via standardized APIs from three supported hardware vendors
2. Carrier EDI feeds, covering over 400 integrated carriers
3. Mobile driver apps, used primarily by owner-operators and smaller fleets without installed telematics hardware

All ingestion pathways feed into a central event bus, redesigned in 2023 under an event-driven architecture led by Ines Kowalski's Platform team, replacing the original batch-processing pipeline.

## Processing and Prediction Layer

Location events are processed in near-real-time to update shipment status and trigger exception alerts. The ETA-prediction model, maintained by the Data Science team under Tomasz Nowak, runs as a separate service that consumes processed location events alongside external weather and traffic data feeds.

## Storage Layer

Shipment and telematics data is stored primarily in a combination of a time-series database (for high-frequency location pings) and a relational database (for shipment metadata, customer configuration, and contract-tier settings). Data is retained for 24 months for historical reporting before being moved to cold storage.

## API and Integration Layer

NimbusAPI exposes REST endpoints and webhooks on top of the processing layer, allowing customers and internal products (FreightTrack, WareFlow dashboards) to consume the same underlying data through a consistent interface.

## Deployment Regions

NimbusFreight operates two primary deployment regions: US-East (AWS), serving North American and APAC customers by default, and an EU region (also AWS), used for customers requiring EU data residency, most commonly Rotterdam-based accounts.

## Scalability Notes

Following the 2022 geospatial indexing redesign led by Wei Zhang, the platform scaled from supporting roughly 15,000 to over 60,000 concurrently tracked shipments without a proportional infrastructure cost increase.
