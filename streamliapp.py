import sys
from pathlib import Path
import streamlit as st

# Ensure parent project folder (where app.py lives) is importable
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from app import SERVICES, SahulatEstimator  # noqa: E402


def apply_dark_theme() -> None:
    """Apply a clean dark-mode look with subtle accent styling."""
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #0E1117;
            color: #F3F4F6;
        }
        .hero-card {
            background: linear-gradient(135deg, #161B26 0%, #1F2937 100%);
            border: 1px solid #2D3748;
            border-radius: 14px;
            padding: 18px 22px;
            margin-bottom: 18px;
        }
        .hero-title {
            font-size: 1.65rem;
            font-weight: 700;
            color: #FFFFFF;
            margin: 0 0 6px 0;
        }
        .hero-sub {
            font-size: 0.95rem;
            color: #9CA3AF;
            margin: 0;
        }
        div[data-testid="stMetric"] {
            background-color: #161B26;
            border: 1px solid #262F40;
            border-radius: 12px;
            padding: 12px 16px;
        }
        .stButton > button {
            background-color: #2563EB;
            color: #FFFFFF;
            border: none;
            border-radius: 8px;
            font-weight: 600;
            padding: 0.5rem 1.2rem;
        }
        .stButton > button:hover {
            background-color: #1D4ED8;
            color: #FFFFFF;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Sahulat Booking Estimator",
        page_icon="PKR",
        layout="wide",
    )
    apply_dark_theme()

    st.markdown(
        """
        <div class="hero-card">
            <p class="hero-title">Sahulat — Booking Cost & Cancellation Estimator</p>
            <p class="hero-sub">
                PKR Price Ranges • 20% Late Fee (&lt; 12h Notice) • Persistent JSON Records
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "estimator" not in st.session_state:
        st.session_state.estimator = SahulatEstimator(filepath=ROOT_DIR / "sahulat_bookings.json")

    estimator: SahulatEstimator = st.session_state.estimator

    # Top summary metrics
    total_bookings = len(estimator.records)
    total_late_fees = sum(item.get("late_fee_pkr", 0) for item in estimator.records)
    avg_max_pkr = (
        round(sum(item.get("max_pkr", 0) for item in estimator.records) / total_bookings)
        if total_bookings > 0
        else 0
    )

    m1, m2, m3 = st.columns(3)
    m1.metric("Saved Estimates", total_bookings)
    m2.metric("Avg Max Cost", f"PKR {avg_max_pkr}")
    m3.metric("Total Late Fees", f"PKR {total_late_fees}")

    st.divider()

    left_col, right_col = st.columns([1, 1.35], gap="large")

    with left_col:
        st.subheader("Add Booking Estimate")
        service = st.selectbox(
            "Select Sahulat Service",
            options=list(SERVICES.keys()),
            format_func=lambda s: s.title(),
        )
        cancel_hours = st.number_input(
            "Cancellation Notice (Hours)",
            min_value=-100.0,
            value=24.0,
            step=0.5,
            help="Less than 12 hours notice adds a 20% late-cancellation fee on base PKR.",
        )

        if st.button("Calculate & Save Estimate"):
            ok, message = estimator.add_record(service, cancel_hours)
            if ok:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    with right_col:
        st.subheader("Saved Estimates & Cost Overview")
        if estimator.records:
            st.dataframe(estimator.records, use_container_width=True, hide_index=True)

            max_by_service: dict[str, list[int]] = {}
            for rec in estimator.records:
                srv = rec["service"]
                max_by_service.setdefault(srv, []).append(rec["max_pkr"])

            chart_values = {
                srv: round(sum(vals) / len(vals)) for srv, vals in max_by_service.items()
            }
            st.caption("Average Max Estimated Cost by Service (PKR)")
            st.bar_chart(chart_values, color="#38BDF8")
        else:
            st.info("No saved estimates yet. Add your first estimate from the left side.")


if __name__ == "__main__":
    main()
