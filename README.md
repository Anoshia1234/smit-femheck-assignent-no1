# Sahulat Booking Cost & Cancellation Estimator (FemHack 2026 — AI&DS Basic)

## Selected Track
- **Track 1: Python Tool Track** — A booking cost estimator for the Sahulat super app that calculates PKR price ranges and late-cancellation fees, with JSON persistence and input/file error handling.

## 5-Line Plan
1. **Problem:** Sahulat households need clear upfront PKR price ranges and late-cancellation fee estimates before booking everyday services.
2. **Input:** Accept service selection (`Home Cleaning`, `AC Repair`, `Tutoring`, `Health Visit`) and cancellation notice hours through a text menu (`1. Add`, `2. View`, `3. Exit`).
3. **Core Logic:** Compute min/max PKR cost ranges from base rates and apply a 20% late-cancellation fee when notice is under 12 hours.
4. **Persistence & Safety:** Save and reload estimates in `sahulat_bookings.json` while handling invalid inputs and missing/corrupt files without crashing.
5. **Verification:** Validate behavior using 3 documented test cases (normal, invalid, edge), a flowchart, and a 5-slide demo.
https://smit-femheck-assignment-qkx5vfbjzzzggv8bkqntz5.streamlit.app/
## How to Run
```bash
python app.py

