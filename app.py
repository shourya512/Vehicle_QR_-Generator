import plotly.express as px
import streamlit as st
import uuid
import pandas as pd
from streamlit_option_menu import option_menu
from io import BytesIO

# --- DATABASE IMPORTS ---
from database import (
    create_tables,
    insert_vehicle,
    login_user,
    get_vehicle,
    get_vehicle_by_id,
    create_user,
    get_total_vehicles,
    get_models_count,
    get_all_vehicles,
    update_vehicle,  
    delete_vehicle   
)

from qr_generator import generate_qr
from pdf_generator import generate_pdf
from pdf_generator import generate_pdf, generate_bulk_qr_pdf

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="Vehicle QR System", layout="wide")

# -----------------------------
# DATABASE INIT
# -----------------------------
create_tables()

# -----------------------------
# SESSION STATE INIT
# -----------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "role" not in st.session_state:
    st.session_state.role = None

if "user_email" not in st.session_state:
    st.session_state.user_email = None

# -----------------------------
# QR VEHICLE PAGE (PUBLIC PAGE)
# -----------------------------
query_params = st.query_params
vehicle_id = query_params.get("id")

if vehicle_id:
    vehicle = get_vehicle_by_id(vehicle_id)
    if vehicle:
        st.title("Vehicle Information")
        st.write("Chassis No:", vehicle[1])
        st.write("Engine No:", vehicle[2])
        st.write("Registration:", vehicle[3])
        st.write("Make Year:", vehicle[4])
        st.write("Model:", vehicle[5])
        st.write("File No:", vehicle[6])
        st.write("Seizing Date:", vehicle[7])

        if st.button("Generate PDF Report"):
            pdf_file = generate_pdf(vehicle)
            with open(pdf_file, "rb") as f:
                st.download_button(
                    label="Download PDF",
                    data=f,
                    file_name="vehicle_report.pdf",
                    mime="application/pdf"
                )
    else:
        st.error("Vehicle not found")
    st.stop()

# -----------------------------
# LOGIN / SIGNUP PAGE
# -----------------------------
if not st.session_state.logged_in:
    st.title("Vehicle Management System")
    auth_menu = st.radio("Authentication", ["Login", "Sign Up"], horizontal=True)

    # LOGIN SECTION
    
    if auth_menu == "Login":
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        
        # --- RESTORED FORGOT PASSWORD SECTION ---
        col_forgot, _ = st.columns([1, 2])
        with col_forgot:
            if st.button("Forgot Password?", type="secondary", help="Click for reset instructions"):
                st.info("Password reset instructions have been sent to your email (Simulation).")
        # ----------------------------------------

        if st.button("Login", type="primary", use_container_width=True):
            user = login_user(email, password)
            if user:
                st.session_state.logged_in = True
                st.session_state.user_email = user[1]
                st.session_state.role = user[4]  # Captured from database
                st.success(f"Welcome {st.session_state.role}!")
                st.rerun()
            else:
                st.error("Invalid Email or Password")

    # SIGNUP SECTION
    elif auth_menu == "Sign Up":
        new_email = st.text_input("Email")
        new_phone = st.text_input("Phone")
        new_pass = st.text_input("Password", type="password")

        if st.button("Create Account", type="primary"):
            if new_email and new_pass:
                try:
                    create_user(new_email, new_phone, new_pass)
                    st.success("✅ Account created! Please switch to 'Login' above to continue.")
                except Exception:
                    st.error("Error: This email is already registered.")
            else:
                st.warning("Please fill in both Email and Password.")
    st.stop()

# -----------------------------
# APP HEADER
# -----------------------------
col1, col2 = st.columns([1,5])
with col1:
    st.image("logo.png", width=80)
with col2:
    st.title("Vehicle QR Management System")

# -----------------------------
# SIDEBAR NAVIGATION
# -----------------------------
with st.sidebar:
    menu = option_menu(
        menu_title="Vehicle System",
        options=["Dashboard", "Add Vehicle", "Upload Excel", "Search Vehicle", "View Vehicles"],
        icons=["speedometer2", "plus-circle", "file-earmark-excel", "search", "table"],
        menu_icon="bike",
        default_index=0,
    )

    st.divider()
    st.write(f"👤 **Role:** {st.session_state.role}")
    st.write(f"📧 {st.session_state.user_email}")

    if st.button("🚪 Logout"):
        st.session_state.logged_in = False
        st.session_state.role = None
        st.rerun()

# -----------------------------
# DASHBOARD
# -----------------------------
if menu == "Dashboard":
    st.subheader("📊 System Overview")
    total_vehicles = get_total_vehicles()
    col1, col2, col3 = st.columns(3)
    col1.metric("🚗 Total Vehicles", total_vehicles)
    col2.metric("🚔 Vehicles Seized", total_vehicles)
    col3.metric("📱 QR Codes Generated", total_vehicles)

    st.divider()
    vehicles = get_all_vehicles()
    if vehicles:
        df = pd.DataFrame(vehicles, columns=["ID", "Chassis", "Engine", "Registration", "MakeYear", "Model", "FileNo", "SeizingDate"])
        
        col1, col2 = st.columns(2)
        with col1:
            model_chart = df["Model"].value_counts().reset_index()
            model_chart.columns = ["Model", "Count"]
            fig = px.pie(model_chart, values="Count", names="Model", title="Model Distribution")
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            year_chart = df["MakeYear"].value_counts().reset_index()
            year_chart.columns = ["Year", "Count"]
            fig = px.bar(year_chart, x="Year", y="Count", title="Vehicles by Make Year")
            st.plotly_chart(fig, use_container_width=True)

        st.divider()
        df["SeizingDate"] = pd.to_datetime(df["SeizingDate"], errors='coerce')
        trend = df.groupby("SeizingDate").size().reset_index(name="Count")
        fig_trend = px.line(trend, x="SeizingDate", y="Count", title="Vehicle Seizure Trend")
        st.plotly_chart(fig_trend, use_container_width=True)
    else:
        st.info("No vehicle data available")

# -----------------------------
# ADD VEHICLE
# -----------------------------
elif menu == "Add Vehicle":
    st.subheader("➕ Add New Vehicle")
    col1, col2, col3 = st.columns(3)
    chassis = col1.text_input("Chassis Number")
    engine = col2.text_input("Engine Number")
    registration = col3.text_input("Registration")

    col4, col5, col6 = st.columns(3)
    make_year = col4.text_input("Make Year")
    model = col5.text_input("Model")
    file_no = col6.text_input("File Number")
    seizing_date = st.date_input("Seizing Date")

    if st.button("Save Vehicle", type="primary"):
        vehicle_id = str(uuid.uuid4())
        data = (vehicle_id, chassis, engine, registration, make_year, model, file_no, str(seizing_date))
        insert_vehicle(data)
        
        url = f"http://localhost:8501/?id={vehicle_id}"
        qr_file = generate_qr(url, f"{vehicle_id}.png")
        st.success("Vehicle saved successfully")
        
        c1, c2 = st.columns(2)
        c1.image(qr_file, width=200)
        c2.code(url)

# -----------------------------
# UPLOAD EXCEL
# -----------------------------
elif menu == "Upload Excel":
    st.subheader("📤 Bulk Upload")
    uploaded_file = st.file_uploader("Upload Excel File", type=["xlsx"])
    if uploaded_file:
        df_upload = pd.read_excel(uploaded_file)
        st.dataframe(df_upload, use_container_width=True)
        if st.button("Insert All Vehicles"):
            for _, row in df_upload.iterrows():
                v_id = str(uuid.uuid4())
                data = (v_id, row["chassis"], row["engine"], row["registration"], row["make_year"], row["model"], row["file_no"], str(row["seizing_date"]))
                insert_vehicle(data)
            st.success("Batch upload complete!")

# -----------------------------
# SEARCH VEHICLE
# -----------------------------
elif menu == "Search Vehicle":
    st.subheader("🔎 Search Database")
    search = st.text_input("Search by Chassis / Engine / Registration / File No")
    if st.button("Search") and search:
        vehicle = get_vehicle(search)
        if vehicle:
            st.success("Vehicle Found")
            c1, c2 = st.columns(2)
            c1.write(f"**Chassis:** {vehicle[1]}\n\n**Engine:** {vehicle[2]}\n\n**Registration:** {vehicle[3]}")
            c2.write(f"**Model:** {vehicle[5]}\n\n**File No:** {vehicle[6]}\n\n**Seizing Date:** {vehicle[7]}")
            
            url = f"http://localhost:8501/?id={vehicle[0]}"
            qr_file = generate_qr(url, f"{vehicle[0]}.png")
            st.image(qr_file, width=150)
        else:
            st.error("No record found.")

# -----------------------------
# VIEW VEHICLES (WITH ADMIN ACTIONS & BULK PRINT)
# -----------------------------
elif menu == "View Vehicles":
    st.subheader("📋 Vehicle Inventory")
    
    # 1. We fetch the data once and save it to 'v_list'
    v_list = get_all_vehicles()

    if v_list:
        # 2. Convert the list to a DataFrame for display
        df = pd.DataFrame(
            v_list,
            columns=["ID", "Chassis", "Engine", "Registration", "Make Year", "Model", "File No", "Seizing Date"]
        )

        search_query = st.text_input("🔍 Quick Filter", "")
        if search_query:
            df = df[df.astype(str).apply(lambda x: x.str.contains(search_query, case=False)).any(axis=1)]

        st.dataframe(df, use_container_width=True)

        # Excel Export logic
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Vehicles')
        
        st.download_button("📥 Export to Excel", output.getvalue(), "inventory.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

        # -----------------------------
        # BULK PRINTING SECTION
        # -----------------------------
        st.divider()
        st.subheader("🖨️ Bulk Printing")
        st.write("Generate a PDF with all QR codes formatted for printing.")
        
        if st.button("Generate Bulk QR PDF", type="primary"):
            with st.spinner("Generating PDF... this may take a moment."):
                # We pass 'v_list' to the generator
                bulk_pdf_path = generate_bulk_qr_pdf(v_list)
                
                with open(bulk_pdf_path, "rb") as f:
                    st.download_button(
                        label="📥 Download Printable QR Sheet",
                        data=f,
                        file_name="vehicle_qr_sheets.pdf",
                        mime="application/pdf"
                    )
            st.success("PDF Ready!")

        # -----------------------------
        # ADMIN SECTION
        # -----------------------------
        if st.session_state.role == "Admin":
            st.divider()
            st.subheader("🛠 Admin Record Actions")
            selected_id = st.selectbox("Select Vehicle ID to Modify", df["ID"].tolist())
            
            if selected_id:
                v_data = df[df["ID"] == selected_id].iloc[0]
                with st.expander(f"Edit/Delete Record: {v_data['Registration']}"):
                    col_a, col_b = st.columns(2)
                    with col_a:
                        new_chassis = st.text_input("Edit Chassis", v_data["Chassis"])
                        new_engine = st.text_input("Edit Engine", v_data["Engine"])
                        new_reg = st.text_input("Edit Registration", v_data["Registration"])
                    with col_b:
                        new_model = st.text_input("Edit Model", v_data["Model"])
                        new_file = st.text_input("Edit File No", v_data["File No"])
                        new_date = st.date_input("Edit Seizing Date", pd.to_datetime(v_data["Seizing Date"]))

                    b_save, b_del, _ = st.columns([1, 1, 3])
                    
                    if b_save.button("💾 Save Changes", type="primary"):
                        update_vehicle(selected_id, (new_chassis, new_engine, new_reg, v_data["Make Year"], new_model, new_file, str(new_date)))
                        st.success("Record updated!")
                        st.rerun()

                    if b_del.button("🗑 Delete Vehicle"):
                        delete_vehicle(selected_id)
                        st.warning(f"Vehicle {selected_id} deleted!")
                        st.rerun()
        else:
            st.info("💡 Only Administrators can modify or delete records.")
    else:
        st.info("No vehicles found")