import streamlit as st
import pandas as pd
from datetime import date

st.set_page_config(page_title="School Manager - Shkolo Lite", page_icon="📚", layout="wide")

# --- INITIALIZE SESSION STATE (MOCK DATABASE) ---
if "students" not in st.session_state:
    st.session_state.students = pd.DataFrame([
        {"ID": 1, "Name": "Alex Ivanov", "Class": "10A", "Email": "alex@school.com"},
        {"ID": 2, "Name": "Maria Petrova", "Class": "10A", "Email": "maria@school.com"},
        {"ID": 3, "Name": "Dimitar Georgiev", "Class": "10B", "Email": "dimitar@school.com"}
    ])

if "grades" not in st.session_state:
    st.session_state.grades = pd.DataFrame([
        {"Student ID": 1, "Name": "Alex Ivanov", "Subject": "Mathematics", "Grade": 5.50, "Type": "Exam", "Date": "2026-03-01"},
        {"Student ID": 1, "Name": "Alex Ivanov", "Subject": "Literature", "Grade": 5.00, "Type": "Homework", "Date": "2026-03-02"},
        {"Student ID": 2, "Name": "Maria Petrova", "Subject": "Mathematics", "Grade": 6.00, "Type": "Exam", "Date": "2026-03-01"},
        {"Student ID": 3, "Name": "Dimitar Georgiev", "Subject": "History", "Grade": 4.50, "Type": "Oral", "Date": "2026-03-03"}
    ])

if "attendance" not in st.session_state:
    st.session_state.attendance = pd.DataFrame([
        {"Student ID": 1, "Name": "Alex Ivanov", "Subject": "Mathematics", "Status": "Late", "Date": "2026-03-04"},
        {"Student ID": 3, "Name": "Dimitar Georgiev", "Subject": "History", "Status": "Absent (Unexcused)", "Date": "2026-03-05"}
    ])

if "announcements" not in st.session_state:
    st.session_state.announcements = pd.DataFrame([
        {"Class": "10A", "Subject": "Mathematics", "Title": "Quadratic Equations Test", "Due Date": "2026-03-15", "Details": "Chapters 4 and 5."},
        {"Class": "All", "Subject": "General", "Title": "Spring Break Notice", "Due Date": "2026-04-01", "Details": "No classes from April 1 to April 10."}
    ])

# Initialize Chat History
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {"role": "assistant", "content": "Hello! I am your Shkolo Lite AI assistant. How can I help you manage your classroom today?"}
    ]

SUBJECTS = ["Mathematics", "Literature", "History", "Physics", "Chemistry", "Biology", "English", "Informatics"]

# --- HEADER & SIDEBAR ---
st.title("📚 School Management & Grading System (Shkolo Lite)")
st.markdown("A complete teacher portal for managing students, grades, attendance, and class announcements.")

menu = st.sidebar.radio(
    "Navigation",
    ["Dashboard", "Manage Students", "Manage Grades", "Attendance Tracker", "Homework & Notices", "Student Report Card", "🤖 Teacher AI Assistant"]
)

# --- 1. DASHBOARD ---
if menu == "Dashboard":
    st.header("Teacher Dashboard")
    
    # Top KPI Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Students", len(st.session_state.students))
    with col2:
        st.metric("Total Grade Entries", len(st.session_state.grades))
    with col3:
        avg_grade = st.session_state.grades["Grade"].mean() if not st.session_state.grades.empty else 0.0
        st.metric("School Average", f"{avg_grade:.2f}")
    with col4:
        unexcused = len(st.session_state.attendance[st.session_state.attendance["Status"] == "Absent (Unexcused)"])
        st.metric("Unexcused Absences", unexcused)

    st.divider()

    # Charts & Recent Activity
    chart_col, recent_col = st.columns([1, 1])
    
    with chart_col:
        st.subheader("Average Grade by Subject")
        if not st.session_state.grades.empty:
            subject_avg = st.session_state.grades.groupby("Subject")["Grade"].mean()
            st.bar_chart(subject_avg)
        else:
            st.info("No grade data available for chart.")

    with recent_col:
        st.subheader("Recent Grades")
        st.dataframe(st.session_state.grades.tail(5), use_container_width=True, hide_index=True)

# --- 2. MANAGE STUDENTS ---
elif menu == "Manage Students":
    st.header("Student Management")
    tab1, tab2 = st.tabs(["View & Filter Students", "Add New Student"])
    
    with tab1:
        classes = ["All"] + sorted(st.session_state.students["Class"].unique().tolist())
        selected_class = st.selectbox("Filter by Class", classes)
        
        filtered_students = st.session_state.students if selected_class == "All" else st.session_state.students[st.session_state.students["Class"] == selected_class]
        st.dataframe(filtered_students, use_container_width=True, hide_index=True)
        
        st.divider()
        if not st.session_state.students.empty:
            st.subheader("Remove Student")
            student_to_delete = st.selectbox("Select Student to Delete", st.session_state.students["Name"])
            if st.button("Delete Student & Records", type="primary"):
                st.session_state.students = st.session_state.students[st.session_state.students["Name"] != student_to_delete]
                st.session_state.grades = st.session_state.grades[st.session_state.grades["Name"] != student_to_delete]
                st.session_state.attendance = st.session_state.attendance[st.session_state.attendance["Name"] != student_to_delete]
                st.success(f"Deleted {student_to_delete} and all associated records!")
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
                    new_row = {"ID": new_id, "Name": name.strip(), "Class": student_class.strip().upper(), "Email": email.strip()}
                    st.session_state.students = pd.concat([st.session_state.students, pd.DataFrame([new_row])], ignore_index=True)
                    st.success(f"Successfully added {name}!")
                    st.rerun()
                else:
                    st.error("Please fill in at least Name and Class.")

# --- 3. MANAGE GRADES ---
elif menu == "Manage Grades":
    st.header("Grade Management")
    tab1, tab2 = st.tabs(["All Grades", "Add Grade"])
    
    with tab1:
        st.dataframe(st.session_state.grades, use_container_width=True)
        
        if not st.session_state.grades.empty:
            st.subheader("Delete a Grade Entry")
            row_to_delete = st.number_input("Enter Row Index to Remove", min_value=0, max_value=len(st.session_state.grades)-1, step=1)
            if st.button("Remove Grade Entry"):
                st.session_state.grades = st.session_state.grades.drop(index=row_to_delete).reset_index(drop=True)
                st.success("Grade entry removed!")
                st.rerun()
        
    with tab2:
        if st.session_state.students.empty:
            st.warning("Please add students first before adding grades.")
        else:
            with st.form("add_grade_form"):
                student_name = st.selectbox("Select Student", st.session_state.students["Name"])
                subject = st.selectbox("Subject", SUBJECTS)
                grade_type = st.selectbox("Assessment Type", ["Exam", "Oral", "Homework", "Project", "Term Grade"])
                grade_val = st.slider("Grade", min_value=2.0, max_value=6.0, step=0.25, value=5.0)
                date_val = st.date_input("Date", value=date.today())
                
                submit_grade = st.form_submit_button("Save Grade")
                
                if submit_grade:
                    student_id = int(st.session_state.students.loc[st.session_state.students["Name"] == student_name, "ID"].values[0])
                    new_grade = {
                        "Student ID": student_id,
                        "Name": student_name,
                        "Subject": subject,
                        "Grade": grade_val,
                        "Type": grade_type,
                        "Date": str(date_val)
                    }
                    st.session_state.grades = pd.concat([st.session_state.grades, pd.DataFrame([new_grade])], ignore_index=True)
                    st.success(f"Added grade {grade_val:.2f} for {student_name} in {subject}!")
                    st.rerun()

# --- 4. ATTENDANCE TRACKER ---
elif menu == "Attendance Tracker":
    st.header("Attendance & Absences")
    tab1, tab2 = st.tabs(["Attendance Log", "Record Absence / Lateness"])

    with tab1:
        st.dataframe(st.session_state.attendance, use_container_width=True, hide_index=True)

    with tab2:
        if st.session_state.students.empty:
            st.warning("No students available.")
        else:
            with st.form("attendance_form"):
                student_name = st.selectbox("Select Student", st.session_state.students["Name"])
                subject = st.selectbox("Subject", SUBJECTS)
                status = st.selectbox("Status", ["Absent (Unexcused)", "Absent (Excused)", "Late"])
                att_date = st.date_input("Date", value=date.today())
                submit_att = st.form_submit_button("Log Attendance")

                if submit_att:
                    student_id = int(st.session_state.students.loc[st.session_state.students["Name"] == student_name, "ID"].values[0])
                    new_att = {
                        "Student ID": student_id,
                        "Name": student_name,
                        "Subject": subject,
                        "Status": status,
                        "Date": str(att_date)
                    }
                    st.session_state.attendance = pd.concat([st.session_state.attendance, pd.DataFrame([new_att])], ignore_index=True)
                    st.success(f"Recorded '{status}' for {student_name}.")
                    st.rerun()

# --- 5. HOMEWORK & NOTICES ---
elif menu == "Homework & Notices":
    st.header("Homework & Class Announcements")
    
    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("Post New Notice")
        with st.form("notice_form"):
            available_classes = ["All"] + sorted(st.session_state.students["Class"].unique().tolist())
            target_class = st.selectbox("Target Class", available_classes)
            subject = st.selectbox("Subject", ["General"] + SUBJECTS)
            title = st.text_input("Title (e.g., Math Homework #4)")
            due_date = st.date_input("Due / Event Date", value=date.today())
            details = st.text_area("Instructions / Details")
            post_btn = st.form_submit_button("Publish")

            if post_btn and title:
                new_notice = {
                    "Class": target_class,
                    "Subject": subject,
                    "Title": title,
                    "Due Date": str(due_date),
                    "Details": details
                }
                st.session_state.announcements = pd.concat([st.session_state.announcements, pd.DataFrame([new_notice])], ignore_index=True)
                st.success("Notice published!")
                st.rerun()

    with col2:
        st.subheader("Active Board")
        for idx, row in st.session_state.announcements.iloc[::-1].iterrows():
            with st.container(border=True):
                st.markdown(f"**[{row['Class']}] {row['Subject']} — {row['Title']}**")
                st.caption(f"Date: {row['Due Date']}")
                st.write(row["Details"])

# --- 6. STUDENT REPORT CARD ---
elif menu == "Student Report Card":
    st.header("Individual Student Report Card")
    if st.session_state.students.empty:
        st.warning("No students available.")
    else:
        selected_student = st.selectbox("Choose Student", st.session_state.students["Name"])
        student_info = st.session_state.students[st.session_state.students["Name"] == selected_student].iloc[0]
        student_grades = st.session_state.grades[st.session_state.grades["Name"] == selected_student]
        student_att = st.session_state.attendance[st.session_state.attendance["Name"] == selected_student]
        
        st.subheader(f"Report Card: {selected_student} (Class {student_info['Class']})")
        st.caption(f"Email: {student_info['Email'] or 'N/A'}")
        
        m1, m2, m3 = st.columns(3)
        avg = student_grades["Grade"].mean() if not student_grades.empty else 0.0
        unexcused_count = len(student_att[student_att["Status"] == "Absent (Unexcused)"])
        excused_count = len(student_att[student_att["Status"] == "Absent (Excused)"])
        
        m1.metric("Overall GPA", f"{avg:.2f}" if avg > 0 else "N/A")
        m2.metric("Unexcused Absences", unexcused_count)
        m3.metric("Excused Absences", excused_count)

        st.divider()

        if student_grades.empty:
            st.info("No grades recorded for this student yet.")
        else:
            c1, c2 = st.columns([3, 2])
            with c1:
                st.markdown("**Grade History & Download**")
                st.dataframe(student_grades[["Subject", "Grade", "Type", "Date"]], use_container_width=True, hide_index=True)
                
                csv = student_grades.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="📥 Download Report Card (CSV)",
                    data=csv,
                    file_name=f"{selected_student.replace(' ', '_')}_report_card.csv",
                    mime="text/csv"
                )
            with c2:
                st.markdown("**Subject Averages**")
                subj_means = student_grades.groupby("Subject")["Grade"].mean()
                st.bar_chart(subj_means)

# --- 7. TEACHER AI ASSISTANT (CHATBOT) ---
elif menu == "🤖 Teacher AI Assistant":
    st.header("🤖 Teacher AI Assistant")
    st.markdown("Ask questions about your students, request teaching ideas, or get help drafting classroom announcements.")

    # Display chat history using Streamlit chat elements
    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Accept user input
    if prompt := st.chat_input("Ask something about your class or students..."):
        # Add user message to state and display
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate intelligent contextual responses based on app state
        response = ""
        lower_prompt = prompt.lower()
        
        if "student" in lower_prompt or "how many" in lower_prompt:
            total_studs = len(st.session_state.students)
            response = f"You currently have **{total_studs} students** enrolled across your classes. You can check the 'Manage Students' tab for a detailed roster."
        elif "average" in lower_prompt or "grade" in lower_prompt:
            if not st.session_state.grades.empty:
                overall_avg = st.session_state.grades["Grade"].mean()
                response = f"The overall school/class average across all recorded grades is **{overall_avg:.2f}**."
            else:
                response = "There are no grades recorded in the system yet."
        elif "absent" in lower_prompt or "attendance" in lower_prompt:
            unexcused = len(st.session_state.attendance[st.session_state.attendance["Status"] == "Absent (Unexcused)"])
            response = f"There are currently **{unexcused} unexcused absence(s)** logged in the system. Check the 'Attendance Tracker' tab for details."
        elif "homework" in lower_prompt or "announcement" in lower_prompt or "notice" in lower_prompt:
            response = "You can easily post new assignments or announcements by visiting the **'Homework & Notices'** tab on the sidebar!"
        else:
            response = f"I'm your Shkolo Lite co-pilot! I can help you summarize student performance, check attendance metrics, or give you advice on lesson planning. You asked: *'{prompt}'*"

        # Add assistant response to state and display
        st.session_state.chat_messages.append({"role": "assistant", "content": response})
        with st.chat_message("assistant"):
            st.markdown(response)
