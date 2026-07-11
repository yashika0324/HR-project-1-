import streamlit as st
import pandas as pd

# ==========================================
#        BACKEND DATA PROCESSING ENGINE
# ==========================================

def process_onboarding_data(df):
    """
    Cleans and processes candidate data based on the exact
    columns from the uploaded onboarding sheet.
    """
    if df.empty:
        return pd.DataFrame(), pd.DataFrame()

    # --- Rule 1: Clean Column Names ---
    # Strip any accidental spaces from headers to prevent errors
    df.columns = df.columns.str.strip()

    # --- Rule 2: Role Categorization ---
    def assign_role_level(years):
        try:
            years = float(years)
            if years == 0: return "Intern / Fresher"
            elif 1 <= years <= 3: return "Junior Associate"
            elif 4 <= years <= 6: return "Mid-Level Specialist"
            return "Senior Lead"
        except (ValueError, TypeError):
            return "Uncategorized"

    if "Experience" in df.columns:
        df["Recommended Role"] = df["Experience"].apply(assign_role_level)
    else:
        df["Recommended Role"] = "Not Provided"

    # --- Rule 3: Age Filter (Terminate > 28 Years Old) ---
    if "Age" in df.columns:
        df["Age"] = pd.to_numeric(df["Age"], errors='coerce')
        
        eligible = df[df["Age"] <= 28].copy()
        terminated = df[df["Age"] > 28].copy()
    else:
        eligible = df.copy()
        terminated = pd.DataFrame()

    return eligible, terminated


# ==========================================
#        FRONTEND / USER INTERFACE
# ==========================================

st.set_page_config(page_title="Automated HR Portal", layout="wide")
st.title("📋 Automated HR Onboarding Engine")
st.markdown("Upload your raw `onboarding_data.csv` file to instantly process your candidates.")

# File Uploader component
uploaded_file = st.file_uploader("Drop your onboarding_data (CSV) here", type=["csv"])

if uploaded_file is not None:
    # 1. Load the raw data
    raw_data = pd.read_csv(uploaded_file)
    
    # 2. Run data through the backend processing engine
    eligible_df, terminated_df = process_onboarding_data(raw_data)
    
    # --- Display Interface ---
    st.header("📈 Monthly Recruitment Metrics")
    
    if "Month" in eligible_df.columns:
        # Group data by Month to show progress tracking dynamically
        monthly_counts = eligible_df["Month"].value_counts()
        
        # Create columns dynamically for each month found in your sheet
        month_cols = st.columns(max(len(monthly_counts), 2))
        for i, (month_name, count) in enumerate(monthly_counts.items()):
            if i < len(month_cols):
                month_cols[i].metric(f"Candidates Hired ({month_name.title()})", f"{count} Applicants")
    else:
        st.info("No 'Month' column detected for tracking.")
        
    st.divider()
    
    # Display the clean actionable database
    st.header("👥 Eligible Candidates For Review")
    if not eligible_df.empty:
        # Match columns exactly with your sheet's names plus our new calculated role
        display_cols = ["Name", "Specialization", "Experience", "Gender", "Age", "Month", "Recommended Role"]
        existing_cols = [c for c in display_cols if c in eligible_df.columns]
        st.dataframe(eligible_df[existing_cols], use_container_width=True)
    else:
        st.info("No candidates match the eligibility criteria.")
        
    # Section showing who was automatically filtered out by backend logic
    if not terminated_df.empty:
        with st.expander("⚠️ View Automatically Filtered Candidates (> 28 Years Old)"):
            terminated_cols = [c for c in ["Name", "Specialization", "Age", "Month"] if c in terminated_df.columns]
            st.dataframe(terminated_df[terminated_cols], use_container_width=True)

else:
    st.info("💡 Awaiting file upload. Please save your Excel sheet as a .csv file and upload it above.")