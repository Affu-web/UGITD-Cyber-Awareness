
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "data" / "awareness.db"


def add_sample_questions():
    print("Starting question setup...")

    if not DATABASE_PATH.exists():
        print("ERROR: Database not found.")
        return

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        cursor = connection.cursor()

        cursor.execute("SELECT COUNT(*) FROM questions")
        count = cursor.fetchone()[0]

        if count > 0:
            print(f"Database already contains {count} questions.")
            return

        questions = [
            (
                "Password Security",
                "Which of these is the strongest password?",
                "password123",
                "12345678",
                "T7#mP9@qL2!x",
                "myname2026",
                "C",
                "A strong password should be long, unique and difficult to guess."
            ),
            (
                "Password Security",
                "What should you do with your password?",
                "Share it with colleagues",
                "Keep it confidential",
                "Write it on your desk",
                "Use it for every account",
                "B",
                "Never share your password with anyone."
            ),
            (
                "Phishing Awareness",
                "You receive an unexpected email asking you to verify your account through a link. What should you do?",
                "Click the link immediately",
                "Reply with your password",
                "Verify the sender and report the suspicious email",
                "Forward it to everyone",
                "C",
                "Suspicious emails should be verified and reported."
            ),
            (
                "Phishing Awareness",
                "Which of these could indicate a phishing email?",
                "An unexpected request for your password",
                "A normal meeting reminder",
                "An email from a known colleague",
                "A scheduled training notice",
                "A",
                "Unexpected requests for sensitive information are a common phishing warning sign."
            ),
            (
                "Safe Internet Use",
                "What should you do before downloading an attachment?",
                "Open it immediately",
                "Check the sender and verify the attachment",
                "Forward it to friends",
                "Disable your antivirus",
                "B",
                "Always verify unexpected attachments before opening them."
            ),
            (
                "Safe Internet Use",
                "What is the safest action when using public Wi-Fi?",
                "Access sensitive accounts without protection",
                "Share your login details",
                "Avoid sensitive transactions on unsecured networks",
                "Disable security settings",
                "C",
                "Avoid accessing sensitive accounts over unsecured public networks."
            )
        ]

        cursor.executemany("""
            INSERT INTO questions (
                topic, question_text, option_a, option_b,
                option_c, option_d, correct_answer, explanation
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, questions)

        connection.commit()

        print("SUCCESS!")
        print("Six questions added successfully.")

        cursor.execute("""
            SELECT topic, COUNT(*)
            FROM questions
            GROUP BY topic
        """)

        for topic, total in cursor.fetchall():
            print(f"{topic}: {total}")

    except sqlite3.Error as error:
        print(f"Database error: {error}")

    finally:
        connection.close()
        print("Script finished.")


if __name__ == "__main__":
    add_sample_questions()
 