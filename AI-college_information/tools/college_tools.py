"""
College Tools for AI College Information Assistant.
Contains implementations of the 4 required tools + academic/faculty lookup:
1. Course information retrieval (get_course_info)
2. Attendance lookup (get_student_attendance)
3. Syllabus search (search_syllabus)
4. Study plan generator (generate_study_plan)
5. Faculty & Academic policy lookup (get_faculty_info)
"""

import json
import math
from pathlib import Path
from typing import Optional, Dict, Any, List
from langchain_core.tools import tool

# Load database from json
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "college_database.json"

def _load_database() -> Dict[str, Any]:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Database not found at {DATA_PATH}")
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


@tool
def get_course_info(course_query: str) -> str:
    """Retrieve detailed information about a course, including course code, title,
    credits, semester, instructor, class schedule, classroom venue, prerequisites, and description.
    
    Args:
        course_query: Course code (e.g., 'CS301', 'CS302', 'AI401') or name/keyword (e.g., 'Database', 'Algorithms', 'Operating Systems').
    """
    db = _load_database()
    query_clean = course_query.strip().lower()
    courses = db.get("courses", [])
    
    matches = []
    for c in courses:
        if (query_clean in c["code"].lower() or 
            query_clean in c["name"].lower() or 
            query_clean in c["department"].lower()):
            matches.append(c)
            
    if not matches:
        available_courses = ", ".join([f"{c['code']} ({c['name']})" for c in courses])
        return f"No course found matching '{course_query}'. Available courses: {available_courses}"
        
    result_lines = []
    for c in matches:
        result_lines.append(
            f"=== Course: {c['code']} - {c['name']} ===\n"
            f"Department: {c['department']} | Semester: {c['semester']} | Credits: {c['credits']}\n"
            f"Instructor: {c['instructor']} ({c['instructor_email']})\n"
            f"Schedule: {c['schedule']} | Venue: {c['classroom']}\n"
            f"Prerequisites: {', '.join(c.get('prerequisites', ['None']))}\n"
            f"Overview: {c['description']}\n"
        )
    return "\n".join(result_lines)


@tool
def get_student_attendance(student_id: str, course_code: Optional[str] = None) -> str:
    """Look up official student attendance records by student ID.
    Calculates attendance percentage, warns if below the 75% minimum threshold,
    and advises how many more consecutive classes must be attended to restore eligibility.
    
    Args:
        student_id: Student identification ID (e.g., 'STU101', 'STU102', 'STU103').
        course_code: Optional specific course code (e.g. 'CS301') to filter by.
    """
    db = _load_database()
    student_id_clean = student_id.strip().upper()
    students = db.get("students", [])
    min_required = db.get("minimum_attendance_required", 75)
    
    student = next((s for s in students if s["student_id"] == student_id_clean), None)
    if not student:
        valid_ids = ", ".join([s["student_id"] for s in students])
        return f"Student ID '{student_id}' not found. Registered sample student IDs are: {valid_ids}"
        
    records = student.get("attendance", {})
    if course_code:
        course_clean = course_code.strip().upper()
        if course_clean in records:
            records = {course_clean: records[course_clean]}
        else:
            return f"No attendance record found for course '{course_code}' under student {student_id_clean}."
            
    report = [
        f"Attendance Record for {student['name']} (ID: {student['student_id']})",
        f"Department: {student['department']} | Semester: {student['semester']}",
        f"College Minimum Attendance Threshold: {min_required}%\n"
    ]
    
    for code, att in records.items():
        held = att["classes_held"]
        attended = att["classes_attended"]
        pct = att["attendance_percentage"]
        status = att["status"]
        
        advice = ""
        if pct < min_required:
            # Formula: (attended + x) / (held + x) >= 0.75
            # attended + x >= 0.75 * held + 0.75 * x
            # 0.25 * x >= 0.75 * held - attended
            # x >= (0.75 * held - attended) / 0.25
            required_extra = math.ceil((0.75 * held - attended) / 0.25)
            advice = f"🚨 ACTION REQUIRED: Must attend next {max(required_extra, 1)} consecutive classes without missing to reach 75%."
        else:
            # How many can be safely missed: (attended) / (held + y) >= 0.75 => held + y <= attended / 0.75 => y <= (attended / 0.75) - held
            can_miss = math.floor((attended / 0.75) - held)
            if can_miss > 0:
                advice = f"✅ In good standing. You can miss up to {can_miss} upcoming classes and remain at or above 75%."
            else:
                advice = "⚠️ On borderline (close to 75%). Cannot afford to miss the next class."
                
        report.append(
            f"• Course: {code} ({att['course_name']})\n"
            f"  - Classes: {attended} attended / {held} total held\n"
            f"  - Percentage: {pct:.2f}% [{status}]\n"
            f"  - Guidance: {advice}\n"
        )
        
    return "\n".join(report)


@tool
def search_syllabus(course_query: str, unit_number: Optional[int] = None, topic_keyword: Optional[str] = None) -> str:
    """Search and retrieve syllabus details for a course, including unit outlines, specific topics,
    learning hours, and recommended textbooks.
    
    Args:
        course_query: Course code (e.g. 'CS301', 'CS302', 'CS305', 'AI401') or course title keywords.
        unit_number: Optional integer (1 to 5) to inspect only that particular unit.
        topic_keyword: Optional keyword to locate matching topics within the syllabus.
    """
    db = _load_database()
    query_clean = course_query.strip().lower()
    syllabi = db.get("syllabus", [])
    
    matched_syllabus = None
    for s in syllabi:
        if query_clean in s["course_code"].lower() or query_clean in s["course_name"].lower():
            matched_syllabus = s
            break
            
    if not matched_syllabus:
        available = ", ".join([f"{s['course_code']} ({s['course_name']})" for s in syllabi])
        return f"No syllabus found matching '{course_query}'. Available syllabi: {available}"
        
    units = matched_syllabus.get("units", [])
    
    # Filter by unit number if provided
    if unit_number is not None:
        units = [u for u in units if u["unit_number"] == unit_number]
        if not units:
            return f"Unit {unit_number} not found for course {matched_syllabus['course_code']}."
            
    # Filter by topic keyword if provided
    if topic_keyword:
        kw = topic_keyword.strip().lower()
        filtered_units = []
        for u in units:
            matching_topics = [t for t in u["topics"] if kw in t.lower() or kw in u["title"].lower()]
            if matching_topics:
                filtered_units.append({**u, "topics": matching_topics})
        units = filtered_units
        if not units:
            return f"No topics matching '{topic_keyword}' found in the syllabus for {matched_syllabus['course_code']}."
            
    output = [
        f"=== Syllabus: {matched_syllabus['course_code']} - {matched_syllabus['course_name']} ==="
    ]
    for u in units:
        output.append(f"\nUnit {u['unit_number']}: {u['title']} (Est. {u['recommended_hours']} hrs)")
        for t in u["topics"]:
            output.append(f"  • {t}")
            
    if not topic_keyword and not unit_number:
        output.append("\nRecommended Textbooks:")
        for tb in matched_syllabus.get("textbooks", []):
            output.append(f"  📖 {tb}")
            
    return "\n".join(output)


@tool
def generate_study_plan(course_code: str, available_hours_per_week: int = 10, target_exam_weeks: int = 4, weak_topics: Optional[str] = None) -> str:
    """Generate a structured, personalized week-by-week study timetable and revision plan
    based on the official syllabus units, target timeframe, and student focus areas.
    
    Args:
        course_code: Course code (e.g. 'CS301', 'CS302', 'CS305', 'AI401').
        available_hours_per_week: Hours the student can dedicate per week (default: 10).
        target_exam_weeks: Number of weeks remaining before exams/milestone (default: 4).
        weak_topics: Optional comma-separated list of topics or units the student finds difficult and wants extra focus on.
    """
    db = _load_database()
    code_clean = course_code.strip().upper()
    syllabi = db.get("syllabus", [])
    course_syl = next((s for s in syllabi if s["course_code"] == code_clean), None)
    
    if not course_syl:
        return f"Course '{course_code}' not found in the syllabus repository. Available: {', '.join([s['course_code'] for s in syllabi])}"
        
    units = course_syl.get("units", [])
    num_units = len(units)
    total_hours_available = available_hours_per_week * target_exam_weeks
    
    plan = [
        f"📅 Personalized Study Plan: {course_syl['course_code']} - {course_syl['course_name']}",
        f"Pacing: {available_hours_per_week} hours/week over {target_exam_weeks} weeks (Total Study Budget: {total_hours_available} hours)",
    ]
    if weak_topics:
        plan.append(f"🎯 Target Priority / Focus Areas: {weak_topics}\n")
    else:
        plan.append("🎯 Standard Comprehensive Syllabus Coverage\n")
        
    # Build schedule week by week
    # If weeks <= 2: crash course; if weeks >= num_units: 1 unit per week + revision
    weeks = max(1, target_exam_weeks)
    daily_commitment = available_hours_per_week / 6 # 6 study days, 1 rest day
    
    if weeks == 1:
        plan.append("--- Week 1: Intensive Accelerated Review ---")
        plan.append(f"• Target: {daily_commitment:.1f} hours/day across 6 days")
        for u in units:
            plan.append(f"  - Unit {u['unit_number']} ({u['title']}): High-yield summary & key problems")
        plan.append("  - Day 6 & 7: Past paper solving & formula sheets.")
    else:
        # Distribute units across weeks - reserving last week for final mock tests & revision
        study_weeks = max(1, weeks - 1)
        units_per_week = num_units / study_weeks
        
        curr_unit_idx = 0
        for w in range(1, study_weeks + 1):
            start_u = int(round((w - 1) * units_per_week))
            end_u = min(num_units, int(round(w * units_per_week)))
            if start_u >= end_u and start_u < num_units:
                end_u = start_u + 1
            allocated_units = units[start_u:end_u]
            
            plan.append(f"--- Week {w}: Conceptual Mastery ({available_hours_per_week} hrs total | ~{daily_commitment:.1f} hrs/day) ---")
            for u in allocated_units:
                is_weak = weak_topics and (str(u["unit_number"]) in weak_topics or any(wt.strip().lower() in u["title"].lower() for wt in weak_topics.split(",")))
                flag = " 🔥 [HIGH PRIORITY FOCUS]" if is_weak else ""
                plan.append(f"  • Unit {u['unit_number']}: {u['title']}{flag}")
                plan.append(f"    Key Topics: {', '.join(u['topics'][:3])}")
            plan.append(f"  • Milestone: Complete end-of-chapter exercises from {course_syl['textbooks'][0].split('-')[0].strip()}\n")
            
        # Final week
        plan.append(f"--- Week {weeks}: Final Revision & Mock Examination ({available_hours_per_week} hrs) ---")
        plan.append("  • Days 1-3: Revisit weak areas, flashcards, formula derivation, and tricky edge cases")
        plan.append("  • Days 4-5: Solve 2 full-length previous year question papers under timed conditions")
        plan.append("  • Day 6: Final quick-reference formula review, rest and sleep well before exam.")
        
    plan.append("\nRecommended Reference Textbooks:")
    for tb in course_syl.get("textbooks", []):
        plan.append(f"  📚 {tb}")
        
    return "\n".join(plan)


@tool
def get_faculty_info(faculty_query: str) -> str:
    """Look up faculty contact information, designation, office location, office consultation hours,
    and academic policies/examination dates.
    
    Args:
        faculty_query: Professor's name (e.g. 'Jenkins', 'Rivera', 'Rostova'), course code, or 'policy'/'exam'.
    """
    db = _load_database()
    q_clean = faculty_query.strip().lower()
    
    # Check policies first
    if "policy" in q_clean or "exam" in q_clean or "rule" in q_clean or "date" in q_clean:
        policies = db.get("academic_policies", {})
        return (
            "=== Apex Academic Policies & Schedules ===\n"
            f"Attendance Policy: {policies.get('attendance_rule')}\n"
            f"Grading Scale: {policies.get('grading_scale')}\n"
            f"Midterm Exams: {policies.get('exam_schedule', {}).get('midterm_exams')}\n"
            f"End Semester Exams: {policies.get('exam_schedule', {}).get('end_semester_exams')}\n"
        )
        
    faculty_list = db.get("faculty", [])
    matches = []
    for f in faculty_list:
        if (q_clean in f["name"].lower() or 
            q_clean in f["department"].lower() or 
            any(q_clean in c.lower() for c in f["courses_taught"])):
            matches.append(f)
            
    if not matches:
        names = ", ".join([f["name"] for f in faculty_list])
        return f"No faculty member found matching '{faculty_query}'. Available faculty: {names}"
        
    res = []
    for f in matches:
        res.append(
            f"=== {f['name']} ({f['designation']}) ===\n"
            f"Department: {f['department']} | Email: {f['email']}\n"
            f"Office: {f['office']}\n"
            f"Office Hours: {f['office_hours']}\n"
            f"Courses Taught: {', '.join(f['courses_taught'])}\n"
            f"Research Areas: {', '.join(f['research_interests'])}\n"
        )
    return "\n".join(res)


college_tools_list = [
    get_course_info,
    get_student_attendance,
    search_syllabus,
    generate_study_plan,
    get_faculty_info
]
