"""
Automated Test Suite for AI College Information Assistant.
Verifies all 4 required tools through the LangGraph StateGraph agent:
1. Course information retrieval
2. Attendance lookup
3. Syllabus search
4. Study plan generator
5. Faculty & Academic policy lookup
"""

import sys
from agent.graph import create_college_agent, run_query


def run_tests():
    print("=" * 70)
    print("🧪 RUNNING AI COLLEGE INFORMATION ASSISTANT VERIFICATION SUITE")
    print("=" * 70)
    
    agent = create_college_agent()
    
    test_cases = [
        {
            "name": "Tool 1: Course Information Retrieval",
            "query": "Tell me about course CS301 Database Management Systems, its instructor and prerequisites.",
            "expected_tool": "get_course_info"
        },
        {
            "name": "Tool 2: Attendance Lookup",
            "query": "Can you check attendance for student ID STU101? Do I have any shortage?",
            "expected_tool": "get_student_attendance"
        },
        {
            "name": "Tool 3: Syllabus Search",
            "query": "Show me the syllabus for CS301 Database Systems, specifically Unit 3 on normalization.",
            "expected_tool": "search_syllabus"
        },
        {
            "name": "Tool 4: Study Plan Generator",
            "query": "Generate a study plan for CS302 with 12 hours per week for 3 weeks before my exams.",
            "expected_tool": "generate_study_plan"
        },
        {
            "name": "Additional: Faculty & Policy Lookup",
            "query": "Who is Dr. Sarah Jenkins and what are her office hours?",
            "expected_tool": "get_faculty_info"
        }
    ]
    
    all_passed = True
    for idx, tc in enumerate(test_cases, 1):
        print(f"\n[{idx}/{len(test_cases)}] Testing: {tc['name']}")
        print(f"Query: \"{tc['query']}\"")
        
        result = run_query(tc["query"], thread_id=f"test_session_{idx}", agent_app=agent)
        
        tools_called = [t["tool"] for t in result["tools_called"]]
        print(f"Tools Dispatched by LangGraph: {tools_called}")
        
        if tc["expected_tool"] in tools_called:
            print("Status: ✅ PASS")
        else:
            print(f"Status: ❌ FAIL (Expected {tc['expected_tool']})")
            all_passed = False
            
        print("-" * 50)
        print("Agent Synthesized Response Preview:")
        # Show first 4 lines of response
        lines = result["reply"].strip().split("\n")
        print("\n".join(lines[:6]))
        if len(lines) > 6:
            print(f"... ({len(lines) - 6} more lines)")
        print("-" * 50)
        
    print("\n" + "=" * 70)
    if all_passed:
        print("🎉 ALL 5 TEST SCENARIOS PASSED SUCCESSFULLY!")
    else:
        print("⚠️ SOME TESTS FAILED. PLEASE REVIEW LOGS.")
    print("=" * 70)
    
    return all_passed


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
