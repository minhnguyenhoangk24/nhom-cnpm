# Traceability and design decisions

Source: supplied Submission #1 (requirements), #2 (UI/sequence/activity/state diagrams), #3 (architecture/classes/methods), and assignment PDF. UI terminology and core business rules retained; this is a new implementation, not a pixel-identical copy or proof of complete report compliance.

| UC | UI | Implementation |
|---|---|---|
| UC01 | Login | http.mjs signed cookie, configured accounts |
| UC02 | UI01 | SearchService.findCandidates/findAlternativeHubs on server |
| UC03 | UI02 | vehicle details and battery |
| UC04 | UI03/04 | ReservationService.getReservationPreview/reserveAtomically/cancelReservation/expireReservation |
| UC05 | Parking | ParkingService.reserve/cancel (active trip) |
| UC06 | UI04 | ReservationService.pickup |
| UC07 | UI05/06 | ReturnService.previewReturn/completeReturnAtomically/classifyVehicle; DockGateway.confirmDockReturn |
| UC08 | Charging (shared) | ChargingService.submitRequest |
| UC09 | Parking (private) | ParkingService.reserve |
| UC10 | UI07/08 | ChargingService request/reschedule/cancel, separate sessions |
| UC11 | UI09 | server-computed network aggregates |
| UC12 | UI09 | warning when free <=2 or available <=2 (chosen MVP thresholds) |
| UC13 | UI10/11 | RedistributionService seven named operations; per-item holds |
| UC14 | Incident | IncidentService report/recover |
| UC15 | Scheduler | ChargingService.schedule (priority rule) |
| UC16 | UI12/13 | SimulationService.runSimulation, isolated baseline, five scenarios |
| UC17 | UI13 | validateAgainstLiveState/apply; explicit confirmation |
| UC18 | Events | simulated telemetry, audit logs; dock and charger ACK actions |

## Synchronize final report

- Deployment view: Browser → Vercel Node API → Neon PostgreSQL. Device simulator is integrated into operator/demo workflow, not a separate IoT host.
- Development view: Presentation → JSON action controller → services → repository; no Next.js/Drizzle required. Authentication uses fixed demo accounts configured by environment variables. UI names/IDs retained; layout and additional screens differ from prototype.
- Domain: entity-level JSONB records with primary keys and uniqueness indexes; relationships enforced by domain code. Parking uses aggregate base occupancy and capacity holds rather than numbered ParkingSlot entities. No registered private vehicle table, trip and plate references are used. Domain class diagrams should reflect these choices.
- UC13: ASSIGNED commits holds; start removes source occupancy and sets items IN_TRANSIT; arrival consumes hold and adds destination occupancy; failure releases hold and moves vehicle to MAINTENANCE off-hub until explicit recovery telemetry. Cancel only before start. No premature PARTIALLY_COMPLETED. Draft proposal is not a persisted order.
- UC10: fixed one-hour schedule, priority = (100-battery) + 30*urgent then createdAt. Affected requests may be rescheduled. Simulated session start/finish is manually triggered rather than linked to a wall-clock device.
- UC16: simulation saves only snapshot/result records; no live version change. UC17 rejects stale versions, applies separate redistribution/scheduler action; redirect recommendation is advisory.
- NFR targets 2s response and 5s state freshness remain unmeasured. Database integration and browser tests must be completed before claiming success.

## Tests

T01: candidate filter test. T02 controlled repository failure tested through HTTP. T03/T04: local serialized concurrency and rollback (not DB). T05/T06 dock timeout/fault; T07/T08 charging fault and reschedule; T09–T12 dispatch validation/partial/cancellation; T13/T14 isolated/stale simulations. See `tests/domain.test.mjs` and `tests/http.test.mjs`. Actual PostgreSQL tests require configured disposable DB.
