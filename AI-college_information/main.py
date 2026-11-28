"""
Interactive Terminal Interface for AI College Information Assistant.
Demonstrates conversational interaction powered by LangGraph state machine.
"""

import sys
from agent.graph import create_college_agent, run_query


def print_banner():
    print("""
========================================================================
 🎓 APEX INSTITUTE OF SCIENCE & TECHNOLOGY
 🤖 AI College Information Assistant
========================================================================
 Supported Services:
  • Course Information Retrieval (schedules, venues, prerequisites)
  • Attendance Lookup & Shortage Alerts (75% minimum threshold rule)
  • Syllabus Search (units, topics, textbooks)
  • Personalized Study Plan Generator (weekly hours, milestones)
  • Faculty & Academic Policies (office hours, exam dates)
========================================================================
 Type 'exit' or 'quit' to end the session.
 Type 'demo' to run through quick preset queries.
""")


def run_demo_queries(agent):
    demos = [
        "What is the attendance status for student STU101?",
        "Tell me about course CS301 Database Management Systems.",
        "What are the topics covered in Unit 3 of the CS301 syllabus?",
        "Generate a 3-week study plan for CS302 with 12 hours per week.",
        "When are the midterm and end-semester exams?"
    ]
    print("\n--- Running Quick Demo Queries ---")
    for q in demos:
        print(f"\n👤 Student: {q}")
        res = run_query(q, thread_id="demo_session", agent_app=agent)
        print(f"\n🤖 Assistant:\n{res['reply']}\n")
        print("-" * 65)


def interactive_cli():
    print_banner()
    agent = create_college_agent()
    session_id = "student_terminal_session"
    
    while True:
        try:
            user_input = input("\n🎓 Student Query > ").strip()
            if not user_input:
                continue
                
            if user_input.lower() in ["exit", "quit", "q"]:
                print("\nGoodbye! Have a productive academic semester! 🎓")
                break
                
            if user_input.lower() == "demo":
                run_demo_queries(agent)
                continue
                
            result = run_query(user_input, thread_id=session_id, agent_app=agent)
            print(f"\n🤖 Assistant:\n{result['reply']}")
            
        except (KeyboardInterrupt, EOFError):
            print("\nSession ended.")
            break


if __name__ == "__main__":
    interactive_cli()
