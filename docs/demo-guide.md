# Demonstration sequence

Use a dedicated database and configured account passwords. For local demo use `npm run demo` with demo1234. Capture your own screenshots from the deployed application for the final PDF.

1. Student: return seeded TR-042 at H03; show timeout first (no change), then OK. Search EVs, view details, reserve, pick up, reserve destination parking, return.
2. Private: reserve parking, request charging with battery/urgency, inspect confirmation; create competing requests for same Hub/date/time to see queue.
3. Operator: view network; report charger failure and inspect affected request; run priority scheduler; simulate start/finish ACK.
4. Operator UC13: H03 → H02, quantity 3; preview, commit ASSIGNED, show holds; start; fail one item and show IN_TRANSIT remains; confirm the other arrivals, show PARTIALLY_COMPLETED. Create another order and cancel before start. Recover failed vehicle by telemetry to Hub with capacity, then close incident.
5. Operator UC16: run each of five scenarios; show sourceVersion/live version match and unchanged network. Run a second scenario then mutate live state; show old recommendation rejected. Run again and confirm separate UC17 action.
6. UC18: send battery telemetry and check event history. Open another browser tab with same or different account; verify visible data refreshes. Test unauthorized API call separately.
7. Record actual build/test output and remaining limitations in final PDF.
