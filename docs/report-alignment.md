# Report alignment review — revision 1.1

Basis: Submission #1 (UC catalogue, FR, BR, NFR); Submission #2 §2.1, §3–5; Submission #3 §1.2, §3, §5–7; official assignment. Original reports are not rewritten by this ZIP.

## UI mapping
| Screen | Route/view key | Actual actions |
|---|---|---|
| UI01 | search | server search by Hub/type/battery/keyword; alternatives |
| UI02 | vehicle | detail and current battery/state |
| UI03 | reserve | server reservation preview and confirm |
| UI04 | reserved | confirmation, cancel, pickup |
| UI05 | return | server capacity preview, simulated dock ACK, confirm |
| UI06 | returned | completed trip and classified vehicle status |
| UI07 | charging (private) | request by date, slot, Hub, plate, battery |
| UI08 | charge-status (private) | request status, cancel, reschedule |
| UI09 | network | shared network metrics, alerts, hub capacity |
| UI10 | redistribute | read-only preview, explicit order confirmation |
| UI11 | orders | assigned/start/cancel, arrival/failure per vehicle |
| UI12 | simulation | five scenarios and intensity |
| UI13 | result | before/after metrics, recommendation, explicit UC17 |

Visual design inherits the original CSS and branding, but screens are not pixel-identical to the original screenshots. Supporting UC pages are additional. Final PDF should use screenshots of the actual deployed UI.

## Submission #3 method mapping (27 named methods)
The code uses JS static service methods and an explicit state/actor argument instead of the UML's implicit dependencies; these are equivalent entry points, not identical language signatures.

- UC02: SearchService.findCandidates, findAlternativeHubs.
- UC04: ReservationService.getReservationPreview, reserveAtomically, cancelReservation, expireReservation.
- UC07: ReturnService.previewReturn, completeReturnAtomically, classifyVehicle; DockGateway.confirmDockReturn.
- UC10: ChargingService.submitRequest, rescheduleAffected, cancelRequest, handleChargerFailure, startSession.
- UC13: RedistributionService.prepareRedistribution, createAction, startDispatch, confirmArrival, reportFailure, recomputeStatus, cancelAssigned.
- UC16/17: SimulationService.createIsolatedSnapshot, runSimulation, evaluateScenario, generateRecommendations, validateAgainstLiveState.

All these names occur in functioning service code. The return preview and reservation preview are read-only; allocation revalidates current state. Low-battery return (<20%, chosen threshold) sets CHARGING (awaiting charging), not AVAILABLE. Operator ACK starts a separate session; shared vehicle becomes AVAILABLE after simulated charging completes. Manual simulator controls deliberately do not represent actual IoT hardware. Fixed charging time windows and manually initiated ACKs are demo simplifications; actual wall-clock charging session eligibility is not enforced. The simulation uses deterministic rule-based metrics; no prediction accuracy claim.

## Required final-document updates
- Actual deployment: Vercel static frontend and Node function, Neon pooled PostgreSQL; simulator controls in same app.
- Concrete implementation uses JSONB entity tables, aggregate capacity (not individual ParkingSlot entity records), three configured accounts, action-based JSON API; align UML/database diagram accordingly.
- Use Submission #3 dispatch status names consistently, not earlier prototype PARTIAL_FAILED. IN_REDISTRIBUTION is excluded from AVAILABLE. In-progress order cannot end early.
- Verify actual NFR response time, freshness and production concurrency with deployed Neon before reporting measurements.
- Direct browser navigation and live Neon/Vercel verification remain unexecuted in this environment. The offline-render test uses a real Chromium DOM and actual local Node API, but bridges HTTP through Python rather than browser network. Node unit/integration tests use memory, not PostgreSQL. No production-ready certification.
- Preserve honest AI usage declaration in final single PDF.
