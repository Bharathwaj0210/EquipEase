
"""EquipEase analytics dashboard."""

import pandas as pd
import plotly.express as px
import streamlit as st

from services import booking_service, equipment_service
from ui.components import render_kpi_card, render_page_header


def render_dashboard_page() -> None:
    """Render analytics using live PostgreSQL data."""

    render_page_header(
        "Dashboard",
        "Monitor equipment inventory, reservations, and utilization.",
        icon="dashboard",
    )

    try:
        equipment_list = equipment_service.list_equipment(status=None)
        bookings_list = booking_service.get_bookings()

    except Exception as exc:
        st.error(f"Unable to load dashboard data: {exc}")
        return

    eq_df = pd.DataFrame(equipment_list)
    bk_df = pd.DataFrame(bookings_list)

    if not bk_df.empty and "status" in bk_df.columns:
        statuses = bk_df["status"].fillna("").str.lower()
        active = int((statuses == "confirmed").sum())
        cancelled = int((statuses == "cancelled").sum())
    else:
        active = 0
        cancelled = 0

    total_equipment = len(eq_df)
    total_reservations = len(bk_df)

    # Dashboard KPIs
    st.markdown("### Overview")

    c1, c2, c3, c4 = st.columns(4, gap="medium")

    with c1:
        render_kpi_card(
            "Total Equipment",
            total_equipment,
            "inventory_2",
        )

    with c2:
        render_kpi_card(
            "Total Reservations",
            total_reservations,
            "event_note",
        )

    with c3:
        render_kpi_card(
            "Active Reservations",
            active,
            "check_circle",
        )

    with c4:
        render_kpi_card(
            "Cancelled Reservations",
            cancelled,
            "cancel",
        )

    st.markdown("---")

    # Analytics
    st.markdown("### Analytics")
    st.caption("Equipment utilization and reservation activity.")

    left, right = st.columns(2, gap="large")

    # Equipment utilization
    with left:
        with st.container(border=True):
            st.markdown("#### Equipment Utilization")
            st.caption("Confirmed reservations for each equipment item.")

            if eq_df.empty:
                st.info("No equipment is available in the inventory.")

            elif "name" not in eq_df.columns:
                st.warning("Equipment names are unavailable.")

            else:
                equipment_counts = pd.DataFrame({
                    "Equipment": eq_df["name"].astype(str),
                })

                if (
                    not bk_df.empty
                    and {"status", "equipment_name"}.issubset(
                        bk_df.columns
                    )
                ):
                    confirmed = bk_df[
                        bk_df["status"].fillna("").str.lower()
                        == "confirmed"
                    ]

                    counts = (
                        confirmed.groupby("equipment_name")
                        .size()
                        .to_dict()
                    )
                else:
                    counts = {}

                equipment_counts["Active Bookings"] = (
                    equipment_counts["Equipment"]
                    .map(counts)
                    .fillna(0)
                    .astype(int)
                )

                equipment_counts = equipment_counts.sort_values(
                    "Active Bookings",
                    ascending=False,
                )

                fig = px.bar(
                    equipment_counts,
                    x="Equipment",
                    y="Active Bookings",
                    color="Active Bookings",
                    color_continuous_scale=["#C7D2FE", "#4F46E5"],
                    text="Active Bookings",
                    template="plotly_white",
                )

                fig.update_traces(
                    textposition="outside",
                    cliponaxis=False,
                )

                fig.update_layout(
                    height=390,
                    margin=dict(l=15, r=15, t=25, b=85),
                    showlegend=False,
                    coloraxis_showscale=False,
                    paper_bgcolor="#FFFFFF",
                    plot_bgcolor="#FFFFFF",
                    font=dict(
                        family="Arial",
                        color="#334155",
                        size=12,
                    ),
                    xaxis=dict(
                        title=None,
                        tickangle=-30,
                        showgrid=False,
                    ),
                    yaxis=dict(
                        title="Number of bookings",
                        rangemode="tozero",
                        gridcolor="#E9EDF5",
                    ),
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True,
                )

                if active == 0:
                    st.caption(
                        "There are currently no confirmed bookings. "
                        "All equipment utilization values are zero."
                    )

    # Reservation trends
    with right:
        with st.container(border=True):
            st.markdown("#### Reservation Trends")
            st.caption(
                "Daily reservation activity, including cancelled bookings."
            )

            if bk_df.empty:
                st.info(
                    "No reservation records are available to plot yet."
                )

            elif not {"start_time", "id"}.issubset(bk_df.columns):
                st.warning("Reservation date information is unavailable.")

            else:
                trend_source = bk_df.copy()

                trend_source["Date"] = pd.to_datetime(
                    trend_source["start_time"],
                    utc=True,
                    errors="coerce",
                ).dt.strftime("%Y-%m-%d")

                trend_source = trend_source.dropna(
                    subset=["Date"]
                )

                if trend_source.empty:
                    st.info("No valid reservation dates were found.")

                else:
                    trend_df = (
                        trend_source.groupby("Date")
                        .size()
                        .reset_index(name="Reservations")
                        .sort_values("Date")
                    )

                    fig = px.line(
                        trend_df,
                        x="Date",
                        y="Reservations",
                        markers=True,
                        template="plotly_white",
                    )

                    fig.update_traces(
                        line=dict(color="#4F46E5", width=3),
                        marker=dict(
                            size=9,
                            color="#4F46E5",
                            line=dict(
                                color="#FFFFFF",
                                width=2,
                            ),
                        ),
                        hovertemplate=(
                            "Date: %{x}<br>"
                            "Reservations: %{y}"
                            "<extra></extra>"
                        ),
                    )

                    fig.update_layout(
                        height=390,
                        margin=dict(l=15, r=15, t=25, b=45),
                        paper_bgcolor="#FFFFFF",
                        plot_bgcolor="#FFFFFF",
                        font=dict(
                            family="Arial",
                            color="#334155",
                            size=12,
                        ),
                        xaxis=dict(
                            title=None,
                            showgrid=False,
                        ),
                        yaxis=dict(
                            title="Number of reservations",
                            rangemode="tozero",
                            gridcolor="#E9EDF5",
                        ),
                        showlegend=False,
                    )

                    st.plotly_chart(
                        fig,
                        use_container_width=True,
                    )

    st.markdown("---")

    # Recent reservations
    st.markdown("### Recent Reservations")
    st.caption("Latest reservation records.")

    if bk_df.empty:
        st.info("No reservations have been recorded yet.")

    else:
        required = [
            "booking_code",
            "equipment_name",
            "user_name",
            "start_time",
            "end_time",
            "status",
        ]

        if not all(col in bk_df.columns for col in required):
            st.warning("Some reservation columns are unavailable.")

        else:
            recent = bk_df[required].copy()

            recent["start_time"] = pd.to_datetime(
                recent["start_time"],
                utc=True,
                errors="coerce",
            ).dt.strftime("%d %b %Y, %H:%M")

            recent["end_time"] = pd.to_datetime(
                recent["end_time"],
                utc=True,
                errors="coerce",
            ).dt.strftime("%d %b %Y, %H:%M")

            recent = recent.rename(
                columns={
                    "booking_code": "Booking ID",
                    "equipment_name": "Equipment",
                    "user_name": "Reserved By",
                    "start_time": "Start Time (UTC)",
                    "end_time": "End Time (UTC)",
                    "status": "Status",
                }
            )

            st.dataframe(
                recent.head(10),
                use_container_width=True,
                hide_index=True,
            )
