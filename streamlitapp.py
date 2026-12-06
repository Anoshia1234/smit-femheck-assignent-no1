import sys
from pathlib import Path
import streamlit as st

# Ensure both current folder and parent folder are importable
CURRENT_DIR = Path(__file__).resolve().parent
PARENT_DIR = CURRENT_DIR.parent

for path in (str(CURRENT_DIR), str(PARENT_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

# Use current folder if app.py is here, otherwise fallback to parent folder
ROOT_DIR = CURRENT_DIR if (CURRENT_DIR / "app.py").exists() else PARENT_DIR

from app import SERVICES, SahulatEstimator  # noqa: E402


def apply_dark_theme() -> None:
    """Apply a high-contrast dark-mode look with clear light text and sky-blue accents."""
    st.markdown(
        """
        <style>
        .stApp {
            background-color: #0B1120;
            color: #F8FAFC;
        }
        [data-testid="stHeader"] {
            background-color: #0B1120;
        }
        h1, h2, h3, h4, p, span, div, label, .stMarkdown, .stCaption {
            color: #F8FAFC !important;
        }
        .hero-card {
            background: linear-gradient(135deg, #132238 0%, #1E293B 100%);
            border: 1px solid #38BDF8;
            border-radius: 14px;
            padding: 18px 22px;
            margin-bottom: 18px;
        }
        .hero-title {
            font-size: 1.65rem;
            font-weight: 700;
            color: #FFFFFF !important;
            margin: 0 0 6px 0;
        }
        .hero-sub {
            font-size: 0.98rem;
            color: #E0F2FE !important;
            margin: 0;
        }
        div[data-testid="stMetric"] {
            background-color: #131C2E;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 14px 18px;
        }
        div[data-testid="stMetric"] label {
            color: #BAE6FD !important;
            font-weight: 600;
        }
        div[data-testid="stMetric"] [data-testid="stMetricValue"] {
            color: #FFFFFF !important;
            font-weight: 700;
        }
        .stButton > button {
            background-color: #0284C7;
            color: #FFFFFF !important;
            border: 1px solid #38BDF8;
            border-radius: 8px;
            font-weight: 600;
            padding: 0.55rem 1.25rem;
        }
        .stButton > button:hover {
            background-color: #0369A1;
            color: #FFFFFF !important;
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
