import streamlit as st
import pandas as pd
import os

# 1. Page Configuration & Theme
st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon="🎓",
    layout="wide"
)

FILENAME = "students.csv"

# 2. Helper Functions
def load_data():
    """Load student data from CSV file or return an empty DataFrame."""
    if os.path.exists("students.csv"):
        return pd.read_csv("students.csv")
    else:
        return pd.DataFrame(columns=["Roll", "Name", "Math", "Science", "English", "Total", "Percentage", "Grade"])

def save_data(df):
    """Save DataFrame to CSV file."""
    df.to_csv("students.csv", index=False)

def calculate_grade(percentage):
    """Calculate Grade based on percentage."""
    if percentage >= 85:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 50:
        return "C"
    else:
        return "F"

# Initialize Data
df = load_data()

# 3. Header Section
st.title("🎓 Student Grade & Performance Analyzer")
st.caption("A clean Streamlit web app built from our Python CLI project.")
st.divider()

# Sidebar Info
st.sidebar.header("⚙️ Dashboard Controls")
st.sidebar.info("Add records, analyze class trends, and download reports from this interactive hub.")

# 4. Main Multi-Tab Navigation
tab1, tab2, tab3 = st.tabs(["➕ Add Student", "📊 Class Analytics", "📋 Records & Export"])

# ==========================================
# TAB 1: ADD STUDENT RECORD (WEB FORM)
# ==========================================
with tab1:
    st.subheader("Add New Student Record")
    
    # Form to prevent app re-running on every input keypress
    with st.form("add_student_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            roll = st.text_input("Roll Number", placeholder="e.g. 101")
            name = st.text_input("Student Name", placeholder="e.g. Rahul Sharma")
            
        with col2:
            math = st.number_input("Math Marks (0-100)", min_value=0, max_value=100, value=75)
            science = st.number_input("Science Marks (0-100)", min_value=0, max_value=100, value=80)
            english = st.number_input("English Marks (0-100)", min_value=0, max_value=100, value=70)
            
        submitted = st.form_submit_button("Submit & Save Record", type="primary")

    if submitted:
        if not roll or not name:
            st.error("⚠️ Please provide both Roll Number and Name!")
        else:
            total = math + science + english
            percentage = round(total / 3, 2)
            grade = calculate_grade(percentage)

            new_entry = pd.DataFrame([{
                "Roll": roll,
                "Name": name,
                "Math": math,
                "Science": science,
                "English": english,
                "Total": total,
                "Percentage": percentage,
                "Grade": grade
            }])

            df = pd.concat([df, new_entry], ignore_index=True)
            save_data(df)

            st.success(f"✅ Record added successfully for **{name}**!")
            
            # Display Quick Result Cards
            m1, m2, m3 = st.columns(3)
            m1.metric("Total Marks", f"{total}/300")
            m2.metric("Percentage", f"{percentage}%")
            m3.metric("Final Grade", grade)

# ==========================================
# TAB 2: CLASS ANALYTICS & CHARTS
# ==========================================
with tab2:
    st.subheader("Class Level Analytics")
    
    if df.empty:
        st.warning("⚠️ No student records found. Add students in the first tab!")
    else:
        # Key Metric Cards
        col1, col2, col3, col4 = st.columns(4)
        
        total_students = len(df)
        class_avg = round(df["Percentage"].mean(), 2)
        top_scorer = df.loc[df["Percentage"].idxmax()]
        pass_count = len(df[df["Grade"] != "F"])

        col1.metric("Total Students", total_students)
        col2.metric("Class Average %", f"{class_avg}%")
        col3.metric("Top Scorer", f"{top_scorer['Name']}", f"{top_scorer['Percentage']}%")
        col4.metric("Pass Rate", f"{pass_count}/{total_students}")

        st.divider()

        # Visual Analytics Charts
        chart_col1, chart_col2 = st.columns(2)
        
        with chart_col1:
            st.write("### 📈 Subject Average Comparison")
            avg_scores = pd.DataFrame({
                "Subject": ["Math", "Science", "English"],
                "Average Marks": [df["Math"].mean(), df["Science"].mean(), df["English"].mean()]
            })
            st.bar_chart(avg_scores.set_index("Subject"))

        with chart_col2:
            st.write("### 🏷️ Grade Distribution")
            grade_counts = df["Grade"].value_counts().reset_index()
            grade_counts.columns = ["Grade", "Count"]
            st.bar_chart(grade_counts.set_index("Grade"))

# ==========================================
# TAB 3: VIEW RECORDS & CSV EXPORT
# ==========================================
with tab3:
    st.subheader("Student Database & Search")
    
    if df.empty:
        st.warning("⚠️ Database is empty.")
    else:
        # Filter and Search Controls
        s_col1, s_col2 = st.columns(2)
        with s_col1:
            search_query = st.text_input("🔍 Search by Name or Roll No")
        with s_col2:
            grade_filter = st.selectbox("Filter by Grade", ["All"] + list(df["Grade"].unique()))

        filtered_df = df.copy()

        # Apply Filters
        if grade_filter != "All":
            filtered_df = filtered_df[filtered_df["Grade"] == grade_filter]

        if search_query:
            filtered_df = filtered_df[
                filtered_df["Name"].str.contains(search_query, case=False, na=False) |
                filtered_df["Roll"].astype(str).str.contains(search_query, case=False, na=False)
            ]

        # Interactive Data Table
        st.dataframe(filtered_df, use_container_width=True)

        # Download CSV Button
        csv_data = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="📥 Download Report as CSV",
            data=csv_data,
            file_name="student_performance_report.csv",
            mime="text/csv",
            type="primary"
        )
