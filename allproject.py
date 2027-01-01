import streamlit as st
import numpy as np
import database

st.set_page_config(
    page_title="StudentSpace | Academic Dashboard",
    page_icon="📘",
    layout="wide",
    initial_sidebar_state="expanded"
)

with open("static/style.css", "r", encoding="utf-8") as file:
    st.markdown(f"<style>{file.read()}</style>", unsafe_allow_html=True)


def initialize_state():
    defaults = {
        "logged_in": False,
        "user_id": None,
        "username": "",
        "delete_subject": None,
        "navigation": "Dashboard"
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


initialize_state()


def set_navigation(page):
    st.session_state.navigation = page


def logout():
    st.session_state.logged_in = False
    st.session_state.user_id = None
    st.session_state.username = ""
    st.session_state.delete_subject = None
    st.session_state.navigation = "Dashboard"


def authentication_page():
    left, right = st.columns([1.08, 0.92], gap="large")

    with left:
        st.markdown("""
        <div class="auth-hero">
            <div class="hero-brand"><span class="brand-mark">S</span> StudentSpace</div>
            <div class="hero-kicker">YOUR PERSONAL ACADEMIC COMPANION</div>
            <h1 class="hero-title">Make every mark<br>count.</h1>
            <p class="hero-copy">A calmer, clearer way to track your subjects, understand your performance and stay focused on your academic goals.</p>
            <div class="hero-points">
                <div><span>✓</span><section><b>One clear overview</b><small>See all your subject results in one place.</small></section></div>
                <div><span>✓</span><section><b>Progress that makes sense</b><small>Follow your scores and spot where to improve.</small></section></div>
                <div><span>✓</span><section><b>Your space, your data</b><small>Your academic records stay linked to your account.</small></section></div>
            </div>
            <div class="hero-bottom">STUDY SMARTER · TRACK BETTER · GROW EVERY DAY</div>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown('<div class="auth-eyebrow">WELCOME TO STUDENTSPACE</div>', unsafe_allow_html=True)
        st.markdown('<div class="auth-title">Your learning journey<br>starts here.</div>', unsafe_allow_html=True)
        st.markdown('<div class="auth-subtitle">Sign in to continue or create a free account.</div>', unsafe_allow_html=True)

        with st.container(border=True):
            login_tab, register_tab = st.tabs(["Sign in", "Create account"])

            with login_tab:
                st.markdown('<div class="form-heading">Welcome back</div>', unsafe_allow_html=True)
                st.markdown('<div class="form-subheading">Enter your details to access your dashboard.</div>', unsafe_allow_html=True)

                with st.form("login_form", clear_on_submit=False):
                    username = st.text_input("Username", placeholder="Enter your username")
                    password = st.text_input("Password", type="password", placeholder="Enter your password")
                    submitted = st.form_submit_button("Sign in to dashboard", type="primary", use_container_width=True)

                if submitted:
                    if not username.strip() or not password:
                        st.warning("Please enter your username and password.")
                    else:
                        user_id = database.login_user(username.strip(), password)
                        if user_id is not None:
                            st.session_state.logged_in = True
                            st.session_state.user_id = user_id
                            st.session_state.username = username.strip()
                            st.session_state.navigation = "Dashboard"
                            st.rerun()
                        else:
                            st.error("The username or password is incorrect.")

            with register_tab:
                st.markdown('<div class="form-heading">Create your account</div>', unsafe_allow_html=True)
                st.markdown('<div class="form-subheading">It only takes a moment to get started.</div>', unsafe_allow_html=True)

                with st.form("register_form", clear_on_submit=True):
                    new_username = st.text_input("Choose a username", placeholder="e.g. alex_studies")
                    new_password = st.text_input("Create password", type="password", placeholder="At least 6 characters")
                    confirm_password = st.text_input("Confirm password", type="password", placeholder="Enter password again")
                    registered = st.form_submit_button("Create my account", type="primary", use_container_width=True)

                if registered:
                    clean_username = new_username.strip()
                    if not clean_username or not new_password or not confirm_password:
                        st.warning("Please complete all fields.")
                    elif len(new_password) < 6:
                        st.warning("Your password must contain at least 6 characters.")
                    elif new_password != confirm_password:
                        st.error("Your passwords do not match.")
                    else:
                        if database.register_user(clean_username, new_password):
                            st.success("Your account is ready. Please sign in.")
                        else:
                            st.error("That username is already taken.")

        st.markdown('<div class="auth-note">By continuing, you are taking a positive step towards better academic habits.</div>', unsafe_allow_html=True)


def sidebar_navigation():
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-logo">
            <span class="sidebar-logo-icon">S</span>
            <span>StudentSpace</span>
        </div>
        <div class="sidebar-label">WORKSPACE</div>
        """, unsafe_allow_html=True)

        st.markdown(
            f'<div class="profile-card"><div class="profile-avatar">{st.session_state.username[:1].upper()}</div><div><small>SIGNED IN AS</small><b>{st.session_state.username}</b></div></div>',
            unsafe_allow_html=True
        )

        page = st.radio(
            "NAVIGATION",
            ["Dashboard", "Add Subject", "Manage Subjects"],
            key="navigation",
            label_visibility="collapsed"
        )

        st.markdown('<div class="sidebar-bottom-label">ACCOUNT</div>', unsafe_allow_html=True)
        st.button("↪  Sign out", key="logout_button", use_container_width=True, on_click=logout)
        st.markdown('<div class="sidebar-footnote">STUDENTSPACE<br>YOUR PROGRESS, IN FOCUS</div>', unsafe_allow_html=True)

    return page


def get_student_data():
    data = database.get_marks(st.session_state.user_id)
    subjects = [item[0] for item in data]
    marks = np.array([item[1] for item in data], dtype=int)
    return data, subjects, marks


def page_header(eyebrow, title, description):
    st.markdown(
        f'<div class="page-heading"><div class="page-eyebrow">{eyebrow}</div><div class="page-title">{title}</div><div class="page-description">{description}</div></div>',
        unsafe_allow_html=True
    )


def dashboard_page(subjects, marks):
    page_header("YOUR OVERVIEW", "Academic dashboard", f"Welcome back, {st.session_state.username}. Here is how your studies are progressing.")

    if len(marks) == 0:
        st.markdown("""
        <div class="empty-state">
            <div class="empty-icon">✦</div>
            <div class="empty-title">Your progress starts with one subject</div>
            <div class="empty-copy">Add your first subject and marks to see your academic overview take shape.</div>
        </div>
        """, unsafe_allow_html=True)
        st.button("＋  Add your first subject", type="primary", on_click=set_navigation, args=("Add Subject",))
        return

    total = int(np.sum(marks))
    average = float(np.mean(marks))
    highest = int(np.max(marks))
    lowest = int(np.min(marks))
    passed = int(np.sum(marks >= 33))
    pass_rate = round((passed / len(marks)) * 100)

    st.markdown('<div class="section-title">PERFORMANCE AT A GLANCE</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("TOTAL SUBJECTS", len(marks), help="Number of subjects in your account")
    c2.metric("AVERAGE SCORE", f"{average:.1f}%")
    c3.metric("HIGHEST SCORE", f"{highest}/100")
    c4.metric("PASS RATE", f"{pass_rate}%")

    st.markdown('<div class="section-title section-spaced">YOUR SUBJECT PERFORMANCE</div>', unsafe_allow_html=True)
    chart_col, summary_col = st.columns([1.65, 1], gap="large")

    with chart_col:
        with st.container(border=True):
            st.markdown('<div class="card-heading">Marks by subject</div><div class="card-subheading">A visual comparison of your current scores</div>', unsafe_allow_html=True)
            st.bar_chart(
                {"Subject": subjects, "Marks": marks},
                x="Subject",
                y="Marks",
                color="#3978E8"
            )

    with summary_col:
        with st.container(border=True):
            st.markdown('<div class="card-heading">Overall result</div><div class="card-subheading">Your current academic standing</div>', unsafe_allow_html=True)
            if np.any(marks < 33):
                grade = "Needs focus"
                st.markdown('<div class="result-status result-warning">● Improvement needed</div>', unsafe_allow_html=True)
            else:
                if average >= 90:
                    grade = "A+"
                elif average >= 80:
                    grade = "A"
                elif average >= 70:
                    grade = "B"
                elif average >= 60:
                    grade = "C"
                else:
                    grade = "D"
                st.markdown('<div class="result-status result-success">● All subjects passed</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="grade-display">{grade}</div>', unsafe_allow_html=True)
            st.caption(f"{passed} out of {len(marks)} subjects currently meet the passing mark.")

    st.markdown('<div class="section-title section-spaced">SUBJECT-WISE PROGRESS</div>', unsafe_allow_html=True)
    with st.container(border=True):
        for subject, mark in zip(subjects, marks):
            label_col, score_col = st.columns([4, 1])
            label_col.markdown(f'<div class="progress-subject">{subject}</div>', unsafe_allow_html=True)
            score_col.markdown(f'<div class="progress-score">{int(mark)}%</div>', unsafe_allow_html=True)
            st.progress(int(mark) / 100)

    with st.expander("View detailed NumPy analysis"):
        st.write("Total marks:", total)
        st.write("Average marks:", round(average, 2))
        st.write("Sorted marks:", np.sort(marks))
        st.write("Subjects with 60 marks or more:", int(np.sum(marks >= 60)))


def add_subject_page(subjects):
    page_header("BUILD YOUR RECORD", "Add a subject", "Save a subject and its marks. You can update the score later whenever you need.")

    form_col, info_col = st.columns([1.35, 0.85], gap="large")
    with form_col:
        with st.container(border=True):
            st.markdown('<div class="card-heading">Subject details</div><div class="card-subheading">Enter the subject information below.</div>', unsafe_allow_html=True)
            with st.form("add_subject_form", clear_on_submit=True):
                subject = st.text_input("Subject name", placeholder="Example: Python Programming")
                marks = st.number_input("Marks obtained", min_value=0, max_value=100, value=0, step=1)
                st.caption("Enter a score between 0 and 100.")
                save = st.form_submit_button("Save subject", type="primary", use_container_width=True)

            if save:
                clean_subject = subject.strip()
                if not clean_subject:
                    st.warning("Please enter a subject name.")
                else:
                    exists = any(clean_subject.casefold() == name.casefold() for name in subjects)
                    database.save_marks(st.session_state.user_id, clean_subject, int(marks))
                    st.success("Subject marks updated." if exists else "Subject added successfully.")
                    st.rerun()

    with info_col:
        with st.container(border=True):
            st.markdown('<div class="side-info-icon">✦</div><div class="card-heading">Keep your progress updated</div><div class="info-copy">Add each subject once. If you enter the same subject again, its marks will be updated instead of creating a duplicate.</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="info-stat"><b>{len(subjects)}</b><span>SUBJECTS SAVED</span></div>', unsafe_allow_html=True)


def update_subject_page(data):
    st.markdown('<div class="card-heading">Update marks</div><div class="card-subheading">Choose a subject and enter its latest score.</div>', unsafe_allow_html=True)
    if not data:
        st.info("No subjects available yet.")
        return

    subjects = [item[0] for item in data]
    selected = st.selectbox("Select subject", subjects)
    current = next(item[1] for item in data if item[0] == selected)
    new_marks = st.number_input("New marks", min_value=0, max_value=100, value=int(current), step=1, key=f"update_{selected}")

    if st.button("Update marks", type="primary", use_container_width=True):
        if database.update_marks(st.session_state.user_id, selected, int(new_marks)):
            st.success("Marks updated successfully.")
        else:
            st.error("Unable to update marks.")
        st.rerun()


def delete_subject_page():
    subject = st.session_state.delete_subject
    if subject is None:
        return

    st.markdown(f'<div class="delete-confirm"><b>Delete {subject}?</b><span>This will permanently remove this subject and its marks.</span></div>', unsafe_allow_html=True)
    yes, no = st.columns(2)
    if yes.button("Confirm delete", type="primary", use_container_width=True):
        database.delete_subject(st.session_state.user_id, subject)
        st.session_state.delete_subject = None
        st.rerun()
    if no.button("Cancel", use_container_width=True):
        st.session_state.delete_subject = None
        st.rerun()


def manage_subjects_page(data):
    page_header("YOUR RECORDS", "Manage subjects", "Review your saved subjects, update marks or remove a subject.")

    if not data:
        st.info("You have not added any subjects yet.")
        st.button("＋  Add a subject", type="primary", on_click=set_navigation, args=("Add Subject",))
        return

    list_col, update_col = st.columns([1.2, 0.9], gap="large")
    with list_col:
        with st.container(border=True):
            st.markdown('<div class="card-heading">Saved subjects</div><div class="card-subheading">Your current subject list</div>', unsafe_allow_html=True)
            for subject, mark in data:
                item_col, score_col, action_col = st.columns([3, 1, 1])
                item_col.markdown(f'<div class="subject-name">{subject}</div>', unsafe_allow_html=True)
                score_col.markdown(f'<div class="subject-mark">{mark}/100</div>', unsafe_allow_html=True)
                if action_col.button("Delete", key=f"delete_{subject}"):
                    st.session_state.delete_subject = subject
                    st.rerun()

    with update_col:
        with st.container(border=True):
            update_subject_page(data)

    delete_subject_page()


def main():
    if not st.session_state.logged_in:
        authentication_page()
        st.stop()

    page = sidebar_navigation()
    data, subjects, marks = get_student_data()

    if page == "Dashboard":
        dashboard_page(subjects, marks)
    elif page == "Add Subject":
        add_subject_page(subjects)
    elif page == "Manage Subjects":
        manage_subjects_page(data)


main()
