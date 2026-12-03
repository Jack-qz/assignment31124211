import streamlit as st
import pandas as pd

st.set_page_config(page_title="School Manager - Shkolo Lite", page_icon="📚", layout="wide")

# Initialize session state for mock database persistence during the session
if "students" not in st.session_state:
    st.session_state.students = pd.DataFrame([
        {"ID": 1, "Name": "Alex Ivanov", "Class": "10A", "Email": "alex@school.com"},
        {"ID": 2, "Name": "Maria Petrova", "Class": "10A", "Email": "maria@school.com"},
        {"ID": 3, "Name": "Dimitar Georgiev", "Class": "10B", "Email": "dimitar@school.com"}
    ])

if "grades" not in st.session_state:
    st.session_state.grades = pd.DataFrame([
        {"Student ID": 1, "Name": "Alex Ivanov", "Subject": "Mathematics", "Grade": 5.50, "Date": "2026-03-01"},
        {"Student ID": 1, "Name": "Alex Ivanov", "Subject": "Literature", "Grade": 5.00, "Date": "2026-03-02"},
        {"Student ID": 2, "Name": "Maria Petrova", "Subject": "Mathematics", "Grade": 6.00, "Date": "2026-03-01"},
        {"Student ID": 3, "Name": "Dimitar Georgiev", "Subject": "History", "Grade": 4.50, "Date": "2026-03-03"}
    ])

st.title("📚 School Management & Grading System (Shkolo Lite)")
st.markdown("A simple Streamlit app for teachers to manage students and record grades.")

# Sidebar Navigation
menu = st.sidebar.selectbox("Navigation", ["Dashboard", "Manage Students", "Manage Grades", "Student Report Card"])

if menu == "Dashboard":
    st.header("Teacher Dashboard")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Students", len(st.session_state.students))
    with col2:
        st.metric("Total Grade Entries", len(st.session_state.grades))
    with col3:
        avg_grade = st.session_state.grades["Grade"].mean() if not st.session_state.grades.empty else 0
        st.metric("Average School Grade", f"{avg_grade:.2f}")

    st.subheader("Recent Grades")
    st.dataframe(st.session_state.grades.tail(5), use_container_width=True)

elif menu == "Manage Students":
    st.header("Student Management")
    
    tab1, tab2 = st.tabs(["View Students", "Add New Student"])
    
    with tab1:
        st.dataframe(st.session_state.students, use_container_width=True)
        
        if not st.session_state.students.empty:
            student_to_delete = st.selectbox("Select Student to Delete", st.session_state.students["Name"])
            if st.button("Delete Student"):
                st.session_state.students = st.session_state.students[st.session_state.students["Name"] != student_to_delete]
                st.success(f"Deleted {student_to_delete}!")
                st.rerun()

    with tab2:
        with st.form("add_student_form"):
            name = st.text_input("Full Name")
            student_class = st.text_input("Class (e.g., 10A)")
            email = st.text_input("Email Address")
            submit_student = st.form_submit_button("Add Student")
            
            if submit_student:
                if name and student_class:
                    new_id = int(st.session_state.students["ID"].max() + 1) if not st.session_state.students.empty else 1
                    new_row = {"ID": new_id, "Name": name, "Class": student_class, "Email": email}
                    st.session_state.students = pd.concat([st.session_state.students, pd.DataFrame([new_row])], ignore_index=True)
                    st.success(f"Successfully added {name}!")
                    st.rerun()
                else:
                    st.error("Please fill in at least Name and Class.")

elif menu == "Manage Grades":
    st.header("Grade Management")
    
    tab1, tab2 = st.tabs(["All Grades", "Add Grade"])
    
    with tab1:
        st.dataframe(st.session_state.grades, use_container_width=True)
        
    with tab2:
        if st.session_state.students.empty:
            st.warning("Please add students first before adding grades.")
        else:
            with st.form("add_grade_form"):
                student_name = st.selectbox("Select Student", st.session_state.students["Name"])
                subject = st.selectbox("Subject", ["Mathematics", "Literature", "History", "Physics", "Chemistry", "Biology", "English", "Informatics"])
                grade_val = st.slider("Grade", min_value=2.0, max_value=6.0, step=0.5, value=5.0)
                date_val = st.date_input("Date")
                
                submit_grade = st.form_submit_button("Save Grade")
                
                if submit_grade:
                    student_id = int(st.session_state.students.loc[st.session_state.students["Name"] == student_name, "ID"].values[0])
                    new_grade = {
                        "Student ID": student_id,
                        "Name": student_name,
                        "Subject": subject,
                        "Grade": grade_val,
                        "Date": str(date_val)
                    }
                    st.session_state.grades = pd.concat([st.session_state.grades, pd.DataFrame([new_grade])], ignore_index=True)
                    st.success(f"Added grade {grade_val} for {student_name} in {subject}!")
                    st.rerun()

elif menu == "Student Report Card":
    st.header("Individual Student Report Card")
    if st.session_state.students.empty:
        st.warning("No students available.")
    else:
        selected_student = st.selectbox("Choose Student", st.session_state.students["Name"])
        student_grades = st.session_state.grades[st.session_state.grades["Name"] == selected_student]
        
        st.subheader(f"Report Card for: {selected_student}")
        if student_grades.empty:
            st.info("No grades recorded for this student yet.")
        else:
            st.dataframe(student_grades, use_container_width=True)
            avg = student_grades["Grade"].mean()
            st.metric("Overall Average Grade", f"{avg:.2f}")
