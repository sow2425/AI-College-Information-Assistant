"""
FastMCP Server for AI College Information Assistant.
Provides Model Context Protocol (MCP) compliant endpoints for:
- Course information retrieval
- Attendance lookup
- Syllabus search
- Study plan generator
- Faculty information & Academic policies

Usage:
    # Run standalone stdio server for MCP clients (Claude Desktop, Antigravity, Cursor):
    python mcp_server.py
"""

from typing import Optional
from fastmcp import FastMCP
from tools.college_tools import (
    get_course_info as _get_course_info,
    get_student_attendance as _get_student_attendance,
    search_syllabus as _search_syllabus,
    generate_study_plan as _generate_study_plan,
    get_faculty_info as _get_faculty_info
)

mcp = FastMCP(
    name="College-Information-MCP-Server"
)

@mcp.tool()
def course_information_retrieval(course_query: str) -> str:
    """Retrieve detailed information about a course, including course code, title,
    credits, semester, instructor, class schedule, classroom venue, prerequisites, and description.
    
    Args:
        course_query: Course code (e.g., 'CS301', 'CS302', 'AI401') or name/keyword (e.g., 'Database', 'Algorithms').
    """
    return _get_course_info.invoke({"course_query": course_query})


@mcp.tool()
def attendance_lookup(student_id: str, course_code: Optional[str] = None) -> str:
    """Look up official student attendance records by student ID.
    Calculates attendance percentage, warns if below the 75% minimum threshold,
    and advises how many more consecutive classes must be attended to restore eligibility.
    
    Args:
        student_id: Student identification ID (e.g., 'STU101', 'STU102', 'STU103').
        course_code: Optional specific course code (e.g. 'CS301') to filter by.
    """
    return _get_student_attendance.invoke({"student_id": student_id, "course_code": course_code})


@mcp.tool()
def syllabus_search(course_query: str, unit_number: Optional[int] = None, topic_keyword: Optional[str] = None) -> str:
    """Search and retrieve syllabus details for a course, including unit outlines, specific topics,
    learning hours, and recommended textbooks.
    
    Args:
        course_query: Course code (e.g. 'CS301', 'CS302', 'CS305', 'AI401') or course title keywords.
        unit_number: Optional integer (1 to 5) to inspect only that particular unit.
        topic_keyword: Optional keyword to locate matching topics within the syllabus.
    """
    return _search_syllabus.invoke({
        "course_query": course_query,
        "unit_number": unit_number,
        "topic_keyword": topic_keyword
    })


@mcp.tool()
def study_plan_generator(course_code: str, available_hours_per_week: int = 10, target_exam_weeks: int = 4, weak_topics: Optional[str] = None) -> str:
    """Generate a structured, personalized week-by-week study timetable and revision plan
    based on the official syllabus units, target timeframe, and student focus areas.
    
    Args:
        course_code: Course code (e.g. 'CS301', 'CS302', 'CS305', 'AI401').
        available_hours_per_week: Hours the student can dedicate per week (default: 10).
        target_exam_weeks: Number of weeks remaining before exams/milestone (default: 4).
        weak_topics: Optional comma-separated list of topics or units the student finds difficult.
    """
    return _generate_study_plan.invoke({
        "course_code": course_code,
        "available_hours_per_week": available_hours_per_week,
        "target_exam_weeks": target_exam_weeks,
        "weak_topics": weak_topics
    })


@mcp.tool()
def faculty_and_academic_lookup(query: str) -> str:
    """Look up faculty contact info, office location, office consultation hours,
    or general academic policies and examination dates.
    
    Args:
        query: Professor's name (e.g. 'Jenkins', 'Rivera'), course code, or 'exam'/'policy'.
    """
    return _get_faculty_info.invoke({"faculty_query": query})


if __name__ == "__main__":
    print("🚀 Starting College Information MCP Server via stdio...")
    mcp.run()
