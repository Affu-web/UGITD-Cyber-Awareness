
import streamlit as st
import sqlite3
from pathlib import Path
from auth import login


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "data" / "awareness.db"
LOGO_PATH = BASE_DIR / "assets" / "ug_logo.png"

if not DATABASE_PATH.is_file():
    st.error(
        "The training database was not found. Please confirm that "
        "'data/awareness.db' exists inside the project folder."
    )
    st.stop()

st.set_page_config(
    page_title="UGITD Cyber Awareness Portal",
    page_icon="🔐",
    layout="wide"
)


# ==========================================
# 2. DATABASE FUNCTIONS
# ==========================================

def get_connection():
    return sqlite3.connect(DATABASE_PATH)


def get_topics():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT DISTINCT topic
        FROM questions
        ORDER BY topic
    """)

    topics = [row[0] for row in cursor.fetchall()]
    connection.close()

    return topics


def get_questions(topic):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, question_text, option_a, option_b,
               option_c, option_d, correct_answer, explanation
        FROM questions
        WHERE topic = ?
        ORDER BY id
    """, (topic,))

    questions = cursor.fetchall()
    connection.close()

    return questions


def save_quiz_result(staff_id, score, total_questions):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO results (
            staff_id,
            score,
            total_questions
        )
        VALUES (?, ?, ?)
    """, (staff_id, score, total_questions))

    connection.commit()
    connection.close()


def get_staff_history(staff_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT score, total_questions, completed_at
        FROM results
        WHERE staff_id = ?
        ORDER BY completed_at DESC
    """, (staff_id,))

    records = cursor.fetchall()
    connection.close()

    return records


# ==========================================
# 3. SESSION INITIALIZATION
# ==========================================

if "user" not in st.session_state:
    st.session_state.user = None

if "active_topic" not in st.session_state:
    st.session_state.active_topic = None

if "last_result" not in st.session_state:
    st.session_state.last_result = None


# ==========================================
# 4. APPLICATION HEADER AND BRANDING
# ==========================================

# Light visual styling for a clean, consistent portal.
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 2.5rem;
        }
        [data-testid="stMetric"] {
            background: rgba(128, 128, 128, 0.08);
            border: 1px solid rgba(128, 128, 128, 0.18);
            padding: 14px 16px;
            border-radius: 12px;
        }
        div.stButton > button,
        div.stFormSubmitButton > button {
            border-radius: 8px;
            font-weight: 600;
        }
    </style>
    """,
    unsafe_allow_html=True
)

header_col1, header_col2 = st.columns([1, 5], vertical_alignment="center")

with header_col1:
    if LOGO_PATH.is_file():
        st.image(str(LOGO_PATH), width=105)
    else:
        st.markdown("### 🔐")

with header_col2:
    st.title("UGITD Cyber Awareness Portal")
    st.caption("University of Ghana | Cybersecurity Awareness Training")
    st.write("Learn, practise and strengthen your cybersecurity awareness.")

st.divider()


# ==========================================
# 5. LOGIN PAGE
# ==========================================

if st.session_state.user is None:

    st.subheader("Sign In")

    with st.form("login_form"):

        staff_id = st.text_input("Staff ID")

        password = st.text_input(
            "Password",
            type="password"
        )

        submitted = st.form_submit_button("Login")

    if submitted:

        user = login(staff_id.strip(), password)

        if user:

            st.session_state.user = user
            st.session_state.active_topic = None
            st.session_state.last_result = None

            st.rerun()

        else:

            st.error("Invalid Staff ID or password.")


# ==========================================
# 6. LOGGED-IN APPLICATION
# ==========================================

else:

    user = st.session_state.user

    st.success(f"Welcome, {user['full_name']}!")

    st.write(f"Staff ID: {user['staff_id']}")

    st.write(f"Account role: {user['role']}")

    st.divider()


    # ======================================
    # 7. ADMINISTRATOR DASHBOARD
    # ======================================

    if user["role"] == "admin":

        st.header("Administrator Dashboard")

        st.write(
            "Monitor cybersecurity training participation "
            "and staff performance."
        )

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'staff'")
        total_staff = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM questions")
        total_questions = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM results")
        total_attempts = cursor.fetchone()[0]

        cursor.execute("""
            SELECT AVG(
                CAST(score AS FLOAT) /
                NULLIF(total_questions, 0) * 100
            )
            FROM results
        """)

        average_score = cursor.fetchone()[0]

        connection.close()

        st.subheader("Training Statistics")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Registered Staff", total_staff)

        col2.metric("Training Questions", total_questions)

        col3.metric("Quiz Attempts", total_attempts)

        col4.metric(
            "Average Score",
            f"{average_score:.1f}%" if average_score is not None else "N/A"
        )

        st.divider()

        st.subheader("Training Topics")

        topics = get_topics()

        if topics:

            for topic in topics:
                st.write(f"📘 {topic}")

        else:

            st.info("No training topics are available.")

        st.divider()

        st.subheader("Staff Quiz Performance")

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                users.staff_id,
                users.full_name,
                results.score,
                results.total_questions,
                results.completed_at
            FROM results
            JOIN users
            ON results.staff_id = users.staff_id
            ORDER BY results.completed_at DESC
        """)

        records = cursor.fetchall()

        connection.close()

        if records:

            for record in records:

                staff_id, name, score, total, completed = record

                percentage = (
                    (score / total) * 100
                    if total > 0 else 0
                )

                with st.expander(f"{name} ({staff_id})"):

                    st.write(f"Score: {score}/{total}")

                    st.write(f"Percentage: {percentage:.1f}%")

                    st.write(f"Completed: {completed}")

        else:

            st.info(
                "No quiz results have been recorded yet."
            )


    # ======================================
    # 8. STAFF LEARNING DASHBOARD
    # ======================================

    elif user["role"] == "staff":

        st.header("Staff Learning Dashboard")

        st.write(
            "Select a cybersecurity topic and test your knowledge."
        )

        topics = get_topics()

        if not topics:

            st.warning("No training questions are available.")

        else:

            selected_topic = st.selectbox(
                "Choose a training topic",
                topics
            )

            st.divider()

            # Start a new quiz

            if st.button("Start Quiz", type="primary"):

                st.session_state.active_topic = selected_topic

                st.session_state.last_result = None

                st.rerun()

            # Display the selected quiz

            if st.session_state.active_topic == selected_topic:

                questions = get_questions(selected_topic)

                if questions:

                    st.subheader(f"{selected_topic} Quiz")

                    st.write(
                        f"Number of questions: {len(questions)}"
                    )

                    with st.form("quiz_form"):

                        submitted_answers = {}

                        for index, question in enumerate(questions, start=1):

                            question_id = question[0]

                            question_text = question[1]

                            options = {
                                "A": question[2],
                                "B": question[3],
                                "C": question[4],
                                "D": question[5]
                            }

                            st.markdown(
                                f"**Question {index}: {question_text}**"
                            )

                            answer = st.radio(
                                "Choose your answer:",
                                options=list(options.keys()),
                                format_func=lambda key, choices=options: (
                                    f"{key}. {choices[key]}"
                                ),
                                key=f"answer_{question_id}"
                            )

                            submitted_answers[question_id] = answer

                            st.divider()

                        submit_quiz = st.form_submit_button(
                            "Submit Answers",
                            type="primary"
                        )

                    if submit_quiz:

                        score = 0
                        review = []

                        for question in questions:

                            question_id = question[0]

                            correct_answer = question[6]

                            explanation = question[7]

                            selected_answer = submitted_answers[question_id]

                            is_correct = (
                                selected_answer == correct_answer
                            )

                            if is_correct:
                                score += 1

                            review.append({
                                "question": question[1],
                                "selected": selected_answer,
                                "correct": correct_answer,
                                "explanation": explanation,
                                "is_correct": is_correct
                            })

                        total = len(questions)

                        # Save result in SQLite
                        save_quiz_result(
                            user["staff_id"],
                            score,
                            total
                        )

                        st.session_state.last_result = {
                            "topic": selected_topic,
                            "score": score,
                            "total": total,
                            "review": review
                        }

                        st.rerun()

            # Display quiz results

            result = st.session_state.last_result

            if result and result["topic"] == selected_topic:

                st.divider()

                st.header("Quiz Results")

                score = result["score"]

                total = result["total"]

                percentage = (
                    (score / total) * 100
                    if total > 0 else 0
                )

                col1, col2 = st.columns(2)

                col1.metric(
                    "Your Score",
                    f"{score}/{total}"
                )

                col2.metric(
                    "Percentage",
                    f"{percentage:.1f}%"
                )

                st.progress(percentage / 100)

                if percentage >= 80:

                    st.success("Excellent work! Keep it up.")

                elif percentage >= 50:

                    st.info(
                        "Good effort! Review the explanations "
                        "to improve your knowledge."
                    )

                else:

                    st.warning(
                        "Keep practising. Review the learning "
                        "material and try again."
                    )

                st.subheader("Answer Review")

                for index, item in enumerate(
                    result["review"], start=1
                ):

                    st.write(
                        f"**Question {index}: {item['question']}**"
                    )

                    st.write(
                        f"Your answer: {item['selected']}"
                    )

                    st.write(
                        f"Correct answer: {item['correct']}"
                    )

                    if item["is_correct"]:

                        st.success("Correct!")

                    else:

                        st.error("Incorrect.")

                    st.info(
                        f"Explanation: {item['explanation']}"
                    )

                    st.divider()

                if st.button("Take Another Quiz"):

                    st.session_state.active_topic = None

                    st.session_state.last_result = None

                    st.rerun()

        # Staff quiz history

        st.divider()

        st.subheader("My Training History")

        history = get_staff_history(user["staff_id"])

        if history:

            for score, total, completed in history:

                percentage = (
                    (score / total) * 100
                    if total > 0 else 0
                )

                st.write(
                    f"Score: {score}/{total} | "
                    f"{percentage:.1f}% | "
                    f"{completed}"
                )

        else:

            st.info("You have not completed any quizzes yet.")

    else:

        st.error("Unrecognised account role.")


    # ======================================
    # 9. LOGOUT
    # ======================================

    st.divider()

    if st.button("Logout"):

        st.session_state.user = None

        st.session_state.active_topic = None

        st.session_state.last_result = None

        st.rerun()
