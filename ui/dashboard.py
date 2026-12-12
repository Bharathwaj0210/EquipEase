"""Equipment and bookings dashboard UI module."""

import pandas as pd
import streamlit as st

from services import booking_service, equipment_service
from ui.components import render_page_header


def render_dashboard_page() -> None:
    """Render the Analytics Dashboard using real PostgreSQL data."""
    render_page_header(
        "Dashboard",
        "Real-time overview of equipment inventory, reservations, and utilization.",
    )

    try:
        equipment_list = equipment_service.list_equipment(status=None)
        bookings_list = booking_service.get_bookings()
    except Exception as exc:
        st.error(f"Failed to load dashboard data: {exc}")
        return

    eq_df = pd.DataFrame(equipment_list)
    bk_df = pd.DataFrame(bookings_list)

    total_equipment = len(eq_df)
    total_bookings = len(bk_df)
    active_bookings = int((bk_df["status"] == "confirmed").sum()) if not bk_df.empty else 0
    cancelled_bookings = int((bk_df["status"] == "cancelled").sum()) if not bk_df.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Equipment", total_equipment)
    c2.metric("Total Reservations", total_bookings)
    c3.metric("Active Bookings", active_bookings)
    c4.metric("Cancelled Bookings", cancelled_bookings)

    st.divider()

    col_left, col_right = st.columns(2, gap="large")

    with col_left:
        st.subheader("Equipment Utilization")
        st.caption("Active (confirmed) bookings per equipment item.")
        if bk_df.empty:
            st.info("No reservations recorded yet.")
        else:
            confirmed_df = bk_df[bk_df["status"] == "confirmed"]
            if confirmed_df.empty:
                st.info("No active reservations to display.")
            else:
                util_df = (
                    confirmed_df.groupby("equipment_name", as_index=False)["id"]
                    .count()
                    .rename(columns={"equipment_name": "Equipment", "id": "Active Bookings"})
                    .sort_values(by="Active Bookings", ascending=False)
                )
                st.bar_chart(
                    util_df,
                    x="Equipment",
                    y="Active Bookings",
                    use_container_width=True,
                )

    with col_right:
        st.subheader("Reservation Trends")
        st.caption("Total reservations grouped by reservation start date.")
        if bk_df.empty:
            st.info("No reservation trends available yet.")
        else:
            trend_source = bk_df.copy()
            trend_source["Date"] = pd.to_datetime(
                trend_source["start_time"], utc=True
            ).dt.strftime("%Y-%m-%d")
            trend_df = (
                trend_source.groupby("Date", as_index=False)["id"]
                .count()
                .rename(columns={"id": "Reservations"})
                .sort_values(by="Date", ascending=True)
            )
            st.line_chart(
                trend_df,
                x="Date",
                y="Reservations",
                use_container_width=True,
            )

    st.divider()
    st.subheader("Recent Reservations")
    if bk_df.empty:
        st.info("No reservations found in the database.")
    else:
        display_cols = [
            "booking_code",
            "equipment_name",
            "user_name",
            "start_time",
            "end_time",
            "status",
        ]
        st.dataframe(bk_df[display_cols], use_container_width=True, hide_index=True)
