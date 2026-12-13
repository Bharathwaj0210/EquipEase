
"""Main entry point for the EquipEase application."""

import html
from datetime import date, datetime, time, timedelta, timezone

import pandas as pd
import streamlit as st

from services import booking_service, equipment_service
from ui.chatbot import render_chatbot_page
from ui.components import (
    inject_custom_css,
    render_page_header,
    status_badge_html,
)
from ui.dashboard import render_dashboard_page


st.set_page_config(
    page_title="EquipEase | AI Equipment Booking",
    page_icon="📦",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_custom_css()


def render_equipment_page() -> None:
    """Render searchable equipment inventory."""

    render_page_header(
        "Equipment Inventory",
        "Explore equipment, check availability, and start a reservation.",
        icon="inventory_2",
    )

    try:
        all_items = equipment_service.list_equipment(status=None)
    except Exception as exc:
        st.error(f"Unable to load equipment inventory: {exc}")
        return

    if not all_items:
        st.info("No equipment has been added to the inventory.")
        return

    categories = ["All"] + sorted(
        {
            item["category"]
            for item in all_items
            if item.get("category")
        }
    )

    statuses = ["All", "available", "maintenance", "retired"]

    # Search and filters
    with st.container(border=True):
        st.markdown("### Find Equipment")

        col1, col2, col3 = st.columns([2, 1, 1])

        with col1:
            search_query = st.text_input(
                "Search equipment",
                placeholder="Search by name or description...",
                key="equipment_search",
            )

        with col2:
            selected_category = st.selectbox(
                "Category",
                categories,
                key="equipment_category",
            )

        with col3:
            selected_status = st.selectbox(
                "Availability",
                statuses,
                index=1,
                key="equipment_status",
            )

    try:
        filtered_items = equipment_service.list_equipment(
            category=(
                None if selected_category == "All"
                else selected_category
            ),
            search=search_query.strip() or None,
            status=(
                None if selected_status == "All"
                else selected_status
            ),
        )
    except Exception as exc:
        st.error(f"Unable to filter equipment: {exc}")
        return

    st.markdown("### Available Inventory")
    st.caption(f"{len(filtered_items)} equipment item(s) found.")

    if not filtered_items:
        st.info("No equipment matches your current filters.")
        return

    # Equipment cards
    cols = st.columns(2, gap="medium")

    for index, item in enumerate(filtered_items):
        with cols[index % 2]:
            safe_name = html.escape(str(item.get("name", "Unnamed Equipment")))
            safe_category = html.escape(str(item.get("category", "General")))
            safe_description = html.escape(
                str(item.get("description") or "No description available.")
            )

            status_html = status_badge_html(item.get("status", ""))

            with st.container(border=True):
                st.markdown(
                    f"""
                    <div style="
                        display:flex;
                        align-items:center;
                        justify-content:space-between;
                        gap:10px;
                        margin-bottom:12px;
                    ">
                        <div style="
                            font-size:1.05rem;
                            font-weight:700;
                            color:#172033;
                        ">
                            {safe_name}
                        </div>
                        {status_html}
                    </div>

                    <div style="margin-bottom:10px;">
                        <span class="ee-badge ee-badge-category">
                            {safe_category}
                        </span>
                    </div>

                    <p style="
                        font-size:0.87rem;
                        line-height:1.6;
                        color:#64748B;
                        min-height:45px;
                        margin-bottom:12px;
                    ">
                        {safe_description}
                    </p>
                    """,
                    unsafe_allow_html=True,
                )

                if item.get("status") == "available":
                    if st.button(
                        "Book this equipment",
                        key=f"book_equipment_{item['id']}",
                        type="primary",
                        use_container_width=True,
                    ):
                        st.session_state["preselected_equipment"] = item["name"]
                        st.session_state["nav_page"] = "Reservations"
                        st.rerun()

                elif item.get("status") == "maintenance":
                    st.button(
                        "Under Maintenance",
                        key=f"maintenance_{item['id']}",
                        disabled=True,
                        use_container_width=True,
                    )

                else:
                    st.button(
                        "Unavailable",
                        key=f"unavailable_{item['id']}",
                        disabled=True,
                        use_container_width=True,
                    )


def render_reservations_page() -> None:
    """Render reservation viewing and management workflows."""

    render_page_header(
        "Reservation Management",
        "Create, view, update, and cancel equipment reservations.",
        icon="calendar_month",
    )

    tab_view, tab_create, tab_manage = st.tabs(
        [
            "All Reservations",
            "New Reservation",
            "Modify / Cancel",
        ]
    )

    # --------------------------------------------------
    # View reservations
    # --------------------------------------------------

    with tab_view:
        st.markdown("### Reservation Records")

        filter_col1, filter_col2, filter_col3 = st.columns(3)

        with filter_col1:
            filter_user = st.text_input(
                "User Name",
                placeholder="Search by user...",
                key="reservation_filter_user",
            )

        with filter_col2:
            filter_code = st.text_input(
                "Booking Code",
                placeholder="Enter booking code...",
                key="reservation_filter_code",
            )

        with filter_col3:
            filter_status = st.selectbox(
                "Status",
                ["All", "confirmed", "cancelled"],
                key="reservation_filter_status",
            )

        try:
            bookings = booking_service.get_bookings(
                user_name=filter_user.strip() or None,
                booking_code=filter_code.strip() or None,
                status=(
                    None if filter_status == "All"
                    else filter_status
                ),
            )

            if not bookings:
                st.info("No reservations match your filters.")

            else:
                df = pd.DataFrame(bookings)

                required_columns = [
                    "booking_code",
                    "equipment_name",
                    "user_name",
                    "start_time",
                    "end_time",
                    "status",
                ]

                if not all(col in df.columns for col in required_columns):
                    st.warning("Some reservation fields are unavailable.")

                else:
                    display_df = df[required_columns].copy()

                    display_df["start_time"] = pd.to_datetime(
                        display_df["start_time"],
                        utc=True,
                        errors="coerce",
                    ).dt.strftime("%d %b %Y, %H:%M")

                    display_df["end_time"] = pd.to_datetime(
                        display_df["end_time"],
                        utc=True,
                        errors="coerce",
                    ).dt.strftime("%d %b %Y, %H:%M")

                    display_df = display_df.rename(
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
                        display_df,
                        use_container_width=True,
                        hide_index=True,
                    )

        except Exception as exc:
            st.error(f"Unable to retrieve reservations: {exc}")

    # --------------------------------------------------
    # Create reservation
    # --------------------------------------------------

    with tab_create:
        st.markdown("### Create a New Reservation")
        st.caption("Enter the equipment and reservation details.")

        try:
            available_equipment = equipment_service.list_equipment(
                status="available"
            )
        except Exception as exc:
            st.error(f"Unable to load available equipment: {exc}")
            available_equipment = []

        if not available_equipment:
            st.warning("No available equipment found.")
        else:
            equipment_names = [
                item["name"] for item in available_equipment
            ]

            preselected = st.session_state.get(
                "preselected_equipment"
            )

            default_index = (
                equipment_names.index(preselected)
                if preselected in equipment_names
                else 0
            )

            with st.form("create_booking_form"):
                selected_equipment = st.selectbox(
                    "Select Equipment",
                    equipment_names,
                    index=default_index,
                )

                user_name = st.text_input(
                    "Your Name",
                    placeholder="Enter your full name",
                )

                purpose = st.text_area(
                    "Reservation Purpose",
                    placeholder="Explain why you need this equipment...",
                    height=100,
                )

                st.markdown("#### Reservation Schedule")

                d_col1, d_col2 = st.columns(2)

                with d_col1:
                    start_date = st.date_input(
                        "Start Date",
                        value=date.today() + timedelta(days=1),
                    )

                    start_time = st.time_input(
                        "Start Time (UTC)",
                        value=time(10, 0),
                    )

                with d_col2:
                    end_date = st.date_input(
                        "End Date",
                        value=date.today() + timedelta(days=1),
                    )

                    end_time = st.time_input(
                        "End Time (UTC)",
                        value=time(12, 0),
                    )

                submitted = st.form_submit_button(
                    "Create Reservation",
                    type="primary",
                    use_container_width=True,
                )

                if submitted:
                    start_dt = datetime.combine(
                        start_date,
                        start_time,
                        tzinfo=timezone.utc,
                    )

                    end_dt = datetime.combine(
                        end_date,
                        end_time,
                        tzinfo=timezone.utc,
                    )

                    if not user_name.strip():
                        st.error("Please enter your name.")

                    elif not purpose.strip():
                        st.error("Please enter the reservation purpose.")

                    elif end_dt <= start_dt:
                        st.error(
                            "End date and time must be after the start date and time."
                        )

                    else:
                        try:
                            result = booking_service.create_booking(
                                equipment_query=selected_equipment,
                                user_name=user_name.strip(),
                                purpose=purpose.strip(),
                                start_time_iso=start_dt.isoformat(),
                                end_time_iso=end_dt.isoformat(),
                            )

                            if result.get("success"):
                                st.success(result["message"])
                                st.session_state.pop(
                                    "preselected_equipment",
                                    None,
                                )
                                st.rerun()

                            else:
                                st.error(
                                    result.get(
                                        "message",
                                        "Unable to create reservation.",
                                    )
                                )

                                alternatives = result.get("alternatives") or []

                                if alternatives:
                                    st.info(
                                        "Available alternatives: "
                                        + ", ".join(
                                            item["name"]
                                            for item in alternatives
                                        )
                                    )

                        except ValueError as exc:
                            st.error(str(exc))

                        except Exception as exc:
                            st.error(
                                f"Reservation creation failed: {exc}"
                            )

    # --------------------------------------------------
    # Modify / cancel reservations
    # --------------------------------------------------

    with tab_manage:
        st.markdown("### Manage Existing Reservations")

        try:
            confirmed_bookings = booking_service.get_bookings(
                status="confirmed"
            )
        except Exception as exc:
            st.error(f"Unable to retrieve active reservations: {exc}")
            confirmed_bookings = []

        if not confirmed_bookings:
            st.info(
                "There are no active confirmed reservations to modify or cancel."
            )

        else:
            booking_options = {
                booking["booking_code"]: booking
                for booking in confirmed_bookings
            }

            selected_code = st.selectbox(
                "Select Active Booking",
                list(booking_options.keys()),
            )

            selected_booking = booking_options[selected_code]

            with st.container(border=True):
                st.markdown("#### Selected Reservation")

                info_col1, info_col2 = st.columns(2)

                with info_col1:
                    st.write(
                        f"**Equipment:** {selected_booking.get('equipment_name', 'N/A')}"
                    )
                    st.write(
                        f"**Reserved By:** {selected_booking.get('user_name', 'N/A')}"
                    )

                with info_col2:
                    st.write(f"**Booking ID:** {selected_code}")
                    st.write("**Status:** Confirmed")

            st.markdown("---")

            col_mod, col_canc = st.columns(2, gap="large")

            # Modify booking
            with col_mod:
                with st.container(border=True):
                    st.markdown("### Modify Reservation")
                    st.caption("Update the schedule or reservation purpose.")

                    with st.form("modify_booking_form"):
                        new_purpose = st.text_input(
                            "New Purpose (optional)"
                        )

                        new_start_date = st.date_input(
                            "New Start Date",
                            value=date.today() + timedelta(days=1),
                        )

                        new_start_time = st.time_input(
                            "New Start Time (UTC)",
                            value=time(14, 0),
                        )

                        new_end_date = st.date_input(
                            "New End Date",
                            value=date.today() + timedelta(days=1),
                        )

                        new_end_time = st.time_input(
                            "New End Time (UTC)",
                            value=time(16, 0),
                        )

                        modify_submitted = st.form_submit_button(
                            "Update Reservation",
                            type="primary",
                            use_container_width=True,
                        )

                        if modify_submitted:
                            start_dt = datetime.combine(
                                new_start_date,
                                new_start_time,
                                tzinfo=timezone.utc,
                            )

                            end_dt = datetime.combine(
                                new_end_date,
                                new_end_time,
                                tzinfo=timezone.utc,
                            )

                            if end_dt <= start_dt:
                                st.error(
                                    "End date and time must be after the start date and time."
                                )
                            else:
                                try:
                                    result = booking_service.modify_booking(
                                        booking_code=selected_code,
                                        start_time_iso=start_dt.isoformat(),
                                        end_time_iso=end_dt.isoformat(),
                                        purpose=new_purpose.strip() or None,
                                    )

                                    if result.get("success"):
                                        st.success(result["message"])
                                        st.rerun()
                                    else:
                                        st.error(
                                            result.get(
                                                "message",
                                                "Unable to update reservation.",
                                            )
                                        )

                                except ValueError as exc:
                                    st.error(str(exc))

                                except Exception as exc:
                                    st.error(
                                        f"Reservation update failed: {exc}"
                                    )

            # Cancel booking
            with col_canc:
                with st.container(border=True):
                    st.markdown("### Cancel Reservation")

                    st.write(
                        "Cancel this reservation to release its equipment time slot."
                    )

                    st.warning(
                        f"Selected booking: {selected_code}"
                    )

                    confirm_cancel = st.checkbox(
                        "I confirm that I want to cancel this reservation.",
                        key=f"confirm_cancel_{selected_code}",
                    )

                    if st.button(
                        "Cancel Reservation",
                        type="secondary",
                        use_container_width=True,
                        disabled=not confirm_cancel,
                    ):
                        try:
                            result = booking_service.cancel_booking(
                                selected_code
                            )

                            if result.get("success"):
                                st.success(result["message"])
                                st.rerun()
                            else:
                                st.error(
                                    result.get(
                                        "message",
                                        "Unable to cancel reservation.",
                                    )
                                )

                        except Exception as exc:
                            st.error(
                                f"Reservation cancellation failed: {exc}"
                            )


def main() -> None:
    """Main application navigation."""

    # Sidebar branding
    st.sidebar.markdown(
        """
        <div class="ee-brand">
            <div class="ee-brand-icon">
                <span class="material-symbols-rounded">precision_manufacturing</span>
            </div>
            <div>
                <div class="ee-brand-name">EquipEase</div>
                <div class="ee-brand-subtitle">AI Equipment Booking</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.sidebar.markdown(
        """
        <p style="
            font-size:0.72rem;
            font-weight:700;
            color:#94A3B8;
            letter-spacing:0.09em;
            margin-bottom:10px;
        ">
            WORKSPACE
        </p>
        """,
        unsafe_allow_html=True,
    )

    pages = [
        "Dashboard",
        "AI Assistant",
        "Equipment",
        "Reservations",
    ]

    if "nav_page" not in st.session_state:
        st.session_state["nav_page"] = "Dashboard"

    if st.session_state["nav_page"] not in pages:
        st.session_state["nav_page"] = "Dashboard"

    page = st.sidebar.radio(
        "Navigation",
        pages,
        key="nav_page",
        format_func=lambda item: {
            "Dashboard": "Dashboard",
            "AI Assistant": "AI Assistant",
            "Equipment": "Equipment Inventory",
            "Reservations": "Reservations",
        }.get(item, item),
        label_visibility="collapsed",
    )

    st.sidebar.markdown("---")

    st.sidebar.markdown(
        """
        <div style="
            padding:10px 5px;
            color:#94A3B8;
            font-size:0.75rem;
            line-height:1.6;
        ">
            <strong style="color:#64748B;">EquipEase</strong><br>
            Intelligent Equipment Management<br>
            Powered by Google Gemini
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Page router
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
