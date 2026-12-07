# Version 1.2: supplemental pages

All existing UC01–UC18 routes remain available, with the same default landing page per role. The additional EXT01–EXT11 labels distinguish optional functionality from the original report. No original UML/report content was changed.

| Page | Access | Implementation |
|---|---|---|
| EXT01 Tổng quan cá nhân | Students | Counts from own trips, parking, charging and tickets, published notices and links |
| EXT02 Danh bạ Mobility Hub | All | Live Hub availability and occupancy, search and slot handoff |
| EXT03 Tra cứu khung giờ sạc | All | Date, Hub, ten slots; student links prefill original charging form |
| EXT04 Lịch sử hoạt động | Students | Own reservation, trip, parking and charging records; filters and CSV |
| EXT05 Thông báo | All | Operator publishes and archives, students see only targeted published notices |
| EXT06 Hỗ trợ & phản hồi | All | Students create and reply to own tickets; operators reply and resolve |
| EXT07 Thiết lập cá nhân | Students | Store preferred Hub, minimum battery and vehicle type; applies to shared search |
| EXT08 Hướng dẫn sử dụng | All | Role-specific FAQ and support link |
| EXT09 Quản lý đội xe | Operator | Fleet state and battery monitoring, filters and CSV |
| EXT10 Báo cáo vận hành | Operator | Current KPI counts, occupancy/status charts, Hub breakdown CSV |
| EXT11 Lịch sử mô phỏng | Operator | Open earlier saved simulation results, retain original version checks |

## Persistent storage and permissions

- `mobility_tickets`: owner, category, subject, text, optional Hub, state, timestamps, replies. Operator resolution requires an operator reply; closed tickets reject further replies.
- `mobility_announcements`: audience, level, text, state and timestamps. Only operators may publish or archive. Student views exclude archived and non-targeted records.
- `mobility_profiles`: one row per account, stored preferences. The authenticated account ID, not a client-supplied ID, determines ownership.
- Existing `mobility_*` tables are retained. `npm run db:init` creates new tables using `CREATE TABLE IF NOT EXISTS` without resetting existing data. Run it before deploying. No external DB migrations were actually executed in the authoring environment.
- New reservation/trip/parking timestamps are recorded when events occur. Earlier records are not backfilled with invented dates.
- All extension mutations use existing transaction, version and audit mechanisms. Consequently an extension write may invalidate a simulation snapshot; this is conservative and intentional.
- Aggregated charging slot occupancy exposes only a count per Hub/date/slot. Availability is informational; original scheduling and ACK rules still apply.

## Demo sequence

1. Sign in as student and open the extension dashboard, Hub directory, and history. Export CSV.
2. In preferences choose H03, 55% minimum battery and a vehicle type. Save; open original search to verify defaults.
3. In Hub directory choose H04, open charging slots, choose a date/slot, and verify the original charging form is prefilled.
4. Create a support ticket. Sign out, sign in as operator, open support, reply and resolve. Sign in as student to see the conversation and resolved state.
5. As operator, publish an announcement for shared students; verify it is visible to student but not private. Archive to remove it from student views.
6. Review fleet filters, export fleet/Hub CSV, and open a previous simulation.
7. On mobile use the original menu drawer; extended navigation scrolls independently.

## Limitations

This remains an MVP with configured demo accounts, simulated devices, no university SSO, no real billing, no physical asset-control service and no external notification delivery. Fleet monitoring is read-only; changes still use existing incident, telemetry, charging and redistribution workflows. Reports show current state and recorded operations, not a calibrated prediction. Existing assignment reports must be updated by the team if optional extensions are included in assessed scope.
