"""Main entry point for the EquipEase Streamlit application."""

from datetime import date, datetime, time, timedelta, timezone

import pandas as pd
import streamlit as st

from services import booking_service, equipment_service
from ui.chatbot import render_chatbot_page
from ui.components import inject_custom_css, render_page_header
from ui.dashboard import render_dashboard_page

st.set_page_config(
    page_title="EquipEase – AI Equipment Booking",
    page_icon="🛠️",
    layout="wide",
)
inject_custom_css()


def render_equipment_page() -> None:
    """Render the Equipment Inventory page."""
    render_page_header(
        "Equipment Inventory",
        "Browse available equipment, search by keyword, or filter by category and status.",
    )

    all_items = equipment_service.list_equipment(status=None)
    categories = ["All"] + sorted({item["category"] for item in all_items})
    statuses = ["All", "available", "maintenance", "retired"]

    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        search_query = st.text_input("Search", placeholder="Search by name or description...")
    with col2:
        selected_cat = st.selectbox("Category", categories)
    with col3:
        selected_status = st.selectbox("Status", statuses, index=1)

    filtered = equipment_service.list_equipment(
        category=None if selected_cat == "All" else selected_cat,
        search=search_query or None,
        status=None if selected_status == "All" else selected_status,
    )

    if not filtered:
        st.info("No equipment matches your current filters.")
        return

    df = pd.DataFrame(filtered)[["id", "name", "category", "status", "description"]]
    st.dataframe(df, use_container_width=True, hide_index=True)


def render_reservations_page() -> None:
    """Render the Reservation Management page."""
    render_page_header(
        "Reservation Management",
        "View, create, modify, or cancel equipment reservations.",
    )

    tab_view, tab_create, tab_manage = st.tabs(
        ["View Reservations", "New Reservation", "Modify / Cancel"]
    )

    with tab_view:
        c1, c2, c3 = st.columns(3)
        with c1:
            filter_user = st.text_input("Filter by User Name")
        with c2:
            filter_code = st.text_input("Filter by Booking Code")
        with c3:
            filter_status = st.selectbox("Status", ["All", "confirmed", "cancelled"])

        bookings = booking_service.get_bookings(
            user_name=filter_user or None,
            booking_code=filter_code or None,
            status=None if filter_status == "All" else filter_status,
        )
        if not bookings:
            st.info("No reservations found.")
        else:
            df = pd.DataFrame(bookings)[
                [
                    "booking_code",
                    "equipment_name",
                    "user_name",
                    "purpose",
                    "start_time",
                    "end_time",
                    "status",
                ]
            ]
            st.dataframe(df, use_container_width=True, hide_index=True)

    with tab_create:
        available_eq = equipment_service.list_equipment(status="available")
        if not available_eq:
            st.warning("No available equipment found.")
        else:
            eq_names = [eq["name"] for eq in available_eq]
            with st.form("create_booking_form"):
                selected_eq = st.selectbox("Equipment", eq_names)
                user_name = st.text_input("Your Name")
                purpose = st.text_area("Purpose")

                d_col1, d_col2 = st.columns(2)
                with d_col1:
                    start_date = st.date_input("Start Date", value=date.today() + timedelta(days=1))
                    start_t = st.time_input("Start Time (UTC)", value=time(10, 0))
                with d_col2:
                    end_date = st.date_input("End Date", value=date.today() + timedelta(days=1))
                    end_t = st.time_input("End Time (UTC)", value=time(12, 0))

                submitted = st.form_submit_button("Create Reservation", type="primary")
                if submitted:
                    start_dt = datetime.combine(start_date, start_t, tzinfo=timezone.utc)
                    end_dt = datetime.combine(end_date, end_t, tzinfo=timezone.utc)
                    try:
                        res = booking_service.create_booking(
                            equipment_query=selected_eq,
                            user_name=user_name,
                            purpose=purpose,
                            start_time_iso=start_dt.isoformat(),
                            end_time_iso=end_dt.isoformat(),
                        )
                        if res.get("success"):
                            st.success(res["message"])
                        else:
                            st.error(res.get("message", "Could not create booking."))
                            alts = res.get("alternatives") or []
                            if alts:
                                st.info(
                                    "Available alternatives: "
                                    + ", ".join(a["name"] for a in alts)
                                )
                    except ValueError as exc:
                        st.error(str(exc))

    with tab_manage:
        confirmed_bookings = booking_service.get_bookings(status="confirmed")
        if not confirmed_bookings:
            st.info("No active confirmed reservations to modify or cancel.")
        else:
            codes = [b["booking_code"] for b in confirmed_bookings]
            selected_code = st.selectbox("Select Active Booking Code", codes)

            col_mod, col_canc = st.columns(2)
            with col_mod:
                st.subheader("Modify Reservation")
                with st.form("modify_booking_form"):
                    new_purpose = st.text_input("New Purpose (optional)")
                    new_start_d = st.date_input("New Start Date", value=date.today() + timedelta(days=1))
                    new_start_t = st.time_input("New Start Time (UTC)", value=time(14, 0))
                    new_end_d = st.date_input("New End Date", value=date.today() + timedelta(days=1))
                    new_end_t = st.time_input("New End Time (UTC)", value=time(16, 0))
                    mod_btn = st.form_submit_button("Update Reservation")
                    if mod_btn:
                        s_dt = datetime.combine(new_start_d, new_start_t, tzinfo=timezone.utc)
                        e_dt = datetime.combine(new_end_d, new_end_t, tzinfo=timezone.utc)
                        try:
                            res = booking_service.modify_booking(
                                booking_code=selected_code,
                                start_time_iso=s_dt.isoformat(),
                                end_time_iso=e_dt.isoformat(),
                                purpose=new_purpose or None,
                            )
                            if res.get("success"):
                                st.success(res["message"])
                            else:
                                st.error(res["message"])
                        except ValueError as exc:
                            st.error(str(exc))

            with col_canc:
                st.subheader("Cancel Reservation")
                st.warning(f"Cancelling **{selected_code}** will release the time slot.")
                if st.button("Cancel Selected Booking", type="secondary"):
                    res = booking_service.cancel_booking(selected_code)
                    if res.get("success"):
                        st.success(res["message"])
                        st.rerun()
                    else:
                        st.error(res["message"])


def main() -> None:
    """Main Streamlit navigation router."""
    st.sidebar.title("🛠️ EquipEase")
    st.sidebar.caption("AI Equipment Booking Assistant")

    page = st.sidebar.radio(
        "Navigation",
        ["Dashboard", "AI Assistant", "Equipment", "Reservations"],
    )

    if page == "Dashboard":
        render_dashboard_page()
    elif page == "AI Assistant":
        render_chatbot_page()
    elif page == "Equipment":
        render_equipment_page()
    elif page == "Reservations":
        render_reservations_page()


if __name__ == "__main__":
    main()
