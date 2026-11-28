# Project 1: AI College Information Assistant

An intelligent, production-ready academic assistant built with **LangGraph** and **Model Context Protocol (MCP)** that handles student inquiries about courses, syllabi, faculty contacts, attendance status (with automated shortage calculation), and personalized study schedules.

---

## 📌 Table of Contents
1. [Project Overview](#project-overview)
2. [Key Capabilities & Tools](#key-capabilities--tools)
3. [System Architecture](#system-architecture)
4. [How It Works (Workflow Breakdown)](#how-it-works-workflow-breakdown)
5. [Directory Structure](#directory-structure)
6. [Quick Start & Execution Guide](#quick-start--execution-guide)
   - [Running the Interactive CLI](#1-interactive-terminal-cli)
   - [Running the Streamlit Web Application](#2-interactive-streamlit-web-ui)
   - [Running the Model Context Protocol (MCP) Server](#3-running-as-an-mcp-server)
   - [Running the Test Verification Suite](#4-automated-test-suite)
7. [Sample Interaction Scenarios](#sample-interaction-scenarios)

---

## 🎯 Project Overview

College students frequently juggle course schedules, syllabus topics, attendance thresholds (such as the mandatory 75% rule), faculty consultation hours, and exam preparation. 

The **AI College Information Assistant** acts as a 24/7 academic advisor that:
- Seamlessly resolves complex student inquiries using structured tools.
- Evaluates attendance compliance and warns if a student risks debarment.
- Synthesizes personalized week-by-week study timetables adapted to student time budgets.
- Supports both **LangGraph native execution** and external **MCP client integrations** (Claude Desktop, Cursor, Antigravity).
- Operates out-of-the-box in deterministic offline simulation mode, with optional support for Google Gemini, OpenAI, or Groq API backends.

---

## 🛠️ Key Capabilities & Required Tools

The assistant exposes four core tools plus faculty/policy search:

| Tool Name | LangChain / Python Function | Description & Behavior |
|---|---|---|
| **1. Course Information Retrieval** | `get_course_info(course_query)` | Retrieves course code, title, credits, semester, instructor name, email, schedule timings, lecture hall, prerequisites, and catalog description. |
| **2. Attendance Lookup** | `get_student_attendance(student_id, course_code)` | Looks up attendance records, computes percentage, alerts if below 75%, and calculates the exact number of consecutive classes required to reach safety. |
| **3. Syllabus Search** | `search_syllabus(course_query, unit_number, topic_keyword)` | Returns unit breakdowns, topic outlines, required lecture hours, and prescribed textbooks. Can filter by unit or specific topic keyword. |
| **4. Study Plan Generator** | `generate_study_plan(course_code, available_hours_per_week, target_exam_weeks, weak_topics)` | Builds a personalized week-by-week timetable, distributes syllabus units across the study budget, flags weak topics for priority revision, and adds mock exam milestones. |
| **5. Faculty & Academic Policies** | `get_faculty_info(faculty_query)` | Resolves professor contact details, office locations, office hours, research fields, and institutional academic regulations / exam schedules. |

---

## 📐 System Architecture

The assistant employs a cyclic **LangGraph StateGraph** architecture with a conversational checkpointer (`MemorySaver`).

### LangGraph State Machine Diagram

```mermaid
graph TD
    User([Student Input / Query]) --> InputState[Initialize MessagesState]
    InputState --> ChatbotNode[Node: chatbot<br/>LLM + Intent Classifier]
    
    ChatbotNode --> Routing{tools_condition<br/>Does message have tool_calls?}
    
    Routing -- Yes (Tool Calls Present) --> ToolNode[Node: tools<br/>LangGraph ToolNode]
    Routing -- No (Direct Response) --> FinalAnswer([End: Output to Student])
    
    subgraph College Tool Engine
        ToolNode --> T1[get_course_info]
        ToolNode --> T2[get_student_attendance]
        ToolNode --> T3[search_syllabus]
        ToolNode --> T4[generate_study_plan]
        ToolNode --> T5[get_faculty_info]
    end
    
    T1 --> ToolMsg[Create ToolMessage with Ground Truth Data]
    T2 --> ToolMsg
    T3 --> ToolMsg
    T4 --> ToolMsg
    T5 --> ToolMsg
    
    ToolMsg --> ReturnToChatbot[Return to Node: chatbot<br/>Synthesize Grounded Response]
    ReturnToChatbot --> FinalAnswer
```

### Dual Interaction Modes: LangGraph & Model Context Protocol (MCP)

```
┌────────────────────────────────────────────────────────┐
│                   Student Interfaces                   │
│   • Streamlit Web UI  • Terminal CLI  • MCP Clients   │
└──────────────────────────┬─────────────────────────────┘
                           │
             ┌─────────────┴─────────────┐
             ▼                           ▼
 ┌───────────────────────┐   ┌───────────────────────────┐
 │    LangGraph Agent    │   │      FastMCP Server       │
 │   • StateGraph        │   │      (mcp_server.py)      │
 │   • Memory Checkpoint │   │   • stdio JSON-RPC        │
 │   • ToolNode Routing  │   │   • Tools for Claude/IDE  │
 └───────────┬───────────┘   └─────────────┬─────────────┘
             │                             │
             └─────────────┬───────────────┘
                           ▼
          ┌───────────────────────────────────┐
          │      College Knowledge Base       │
          │   (data/college_database.json)    │
          │ • Courses     • Attendance        │
          │ • Syllabi     • Faculty & Exams   │
          └───────────────────────────────────┘
```

---

## 🔄 How It Works (Workflow Breakdown)

1. **Step 1: Input & Context Ingestion**
   - The student submits a question (e.g. *"What is my attendance status for STU101 in CS302?"*).
   - LangGraph loads conversation history from `MemorySaver` using the student's unique `thread_id`.

2. **Step 2: Intent Classification & Tool Dispatch (`chatbot` node)**
   - The model inspects the latest query.
   - If specialized data is needed, it issues structured `tool_calls` specifying the tool name and validated arguments (e.g., `{"name": "get_student_attendance", "args": {"student_id": "STU101", "course_code": "CS302"}}`).

3. **Step 3: Tool Execution (`tools` node)**
   - LangGraph's prebuilt `ToolNode` intercepts the `tool_calls` and executes the matching Python tool against `data/college_database.json`.
   - The tool performs domain logic (e.g., calculates `attended / held = 28/40 = 70%`, detects shortage `< 75%`, and calculates `(0.75 * held - attended) / 0.25 = 8` consecutive classes needed).

4. **Step 4: Synthesis & Grounded Response**
   - The tool output is packaged into a `ToolMessage` and returned to the `chatbot` node.
   - The agent reads the factual data and formats an empathetic, formatted student advisory response.

5. **Step 5: Completion & State Persistence**
   - LangGraph verifies that no further tool calls are required (`tools_condition` routes to `END`).
   - The final output is returned to the user, and the thread state is updated.

---

## 📁 Directory Structure

```
day-12/
├── data/
│   └── college_database.json      # Structured mock data (courses, syllabus, students, faculty, rules)
├── tools/
│   ├── __init__.py                # Tool exports
│   └── college_tools.py           # Implementation of all 5 tools using @tool decorator
├── agent/
│   ├── __init__.py                # Agent exports
│   ├── llm_factory.py             # LLM provider loader & Offline Deterministic Assistant
│   └── graph.py                   # LangGraph StateGraph, ToolNode, memory compilation
├── mcp_server.py                  # FastMCP Model Context Protocol server
├── main.py                        # Interactive terminal CLI with quick demos
├── app_streamlit.py               # Full interactive Web GUI with chat & tool tabs
├── test_agent.py                  # Automated verification suite testing all 5 tools
├── requirements.txt               # Dependencies
└── README.md                      # Documentation
```

---

## 🚀 Quick Start & Execution Guide

### Prerequisites
- Python 3.10+ (Tested on Python 3.10 through 3.15)
- Standard dependencies: `langgraph`, `langchain-core`, `fastmcp`, `streamlit`

Install dependencies:
```bash
pip install -r requirements.txt
```

---

### 1. Interactive Terminal CLI
Run the command-line interface:
```bash
python main.py
```
- Type any question directly (e.g. *"Show me the syllabus for CS301 Unit 2"*).
- Type `demo` to automatically run through sample queries across all tools.
- Type `exit` to quit.

---

### 2. Interactive Streamlit Web UI
Launch the rich graphical interface using either method:

**Option A (Using the launcher script - Recommended):**
```powershell
.\run_web.bat
```
*(Or double-click `run_web.bat` in File Explorer)*

**Option B (Via Python module):**
```powershell
& "$env:LOCALAPPDATA\Python\bin\python.exe" -m streamlit run app_streamlit.py
```
**Features in the Web App:**
- **AI Chat Tab**: Interactive conversation with real-time badges showing which LangGraph tools were called.
- **Direct Tool Workstation**:
  - *Attendance Lookup*: Check attendance percentage and shortfall warnings.
  - *Course Catalog*: Explore courses, venues, prerequisites, and instructors.
  - *Syllabus Search*: Search units and topics with keyword filtering.
  - *Study Plan Generator*: Set study hours per week, target exam weeks, and weak topics to generate a customized preparation schedule.
- **Architecture Tab**: Interactive Mermaid workflow diagrams and system details.

---

### 3. Running as an MCP Server
The project includes a FastMCP server implementation:
```bash
python mcp_server.py
```
To connect it to **Claude Desktop**, add the following snippet to your `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "college-assistant": {
      "command": "python",
      "args": [
        "c:/Users/sowmy/Downloads/day-12/mcp_server.py"
      ]
    }
  }
}
```

---

### 4. Automated Test Suite
To verify all tools and LangGraph state transitions:
```bash
python test_agent.py
```
Expected output:
```text
======================================================================
🧪 RUNNING AI COLLEGE INFORMATION ASSISTANT VERIFICATION SUITE
======================================================================

[1/5] Testing: Tool 1: Course Information Retrieval
Tools Dispatched by LangGraph: ['get_course_info']
Status: ✅ PASS
--------------------------------------------------
[2/5] Testing: Tool 2: Attendance Lookup
Tools Dispatched by LangGraph: ['get_student_attendance']
Status: ✅ PASS
--------------------------------------------------
[3/5] Testing: Tool 3: Syllabus Search
Tools Dispatched by LangGraph: ['search_syllabus']
Status: ✅ PASS
--------------------------------------------------
[4/5] Testing: Tool 4: Study Plan Generator
Tools Dispatched by LangGraph: ['generate_study_plan']
Status: ✅ PASS
--------------------------------------------------
[5/5] Testing: Additional: Faculty & Policy Lookup
Tools Dispatched by LangGraph: ['get_faculty_info']
Status: ✅ PASS
--------------------------------------------------
======================================================================
🎉 ALL 5 TEST SCENARIOS PASSED SUCCESSFULLY!
======================================================================
```

---

## 💬 Sample Interaction Scenarios

### Scenario 1: Attendance Shortage Alert
> **Student:** "Can you check attendance for student ID STU101? Do I have any shortage?"
> 
> **Assistant:**
> ```text
> Attendance Record for Aarav Sharma (ID: STU101)
> Department: Computer Science | Semester: 5
> College Minimum Attendance Threshold: 75%
> 
> • Course: CS301 (Database Management Systems)
>   - Classes: 38 attended / 42 total held
>   - Percentage: 90.48% [Safe]
>   - Guidance: ✅ In good standing. You can miss up to 8 upcoming classes.
> 
> • Course: CS302 (Design and Analysis of Algorithms)
>   - Classes: 28 attended / 40 total held
>   - Percentage: 70.00% [Low Attendance Warning (<75%)]
>   - Guidance: 🚨 ACTION REQUIRED: Must attend next 8 consecutive classes without missing to reach 75%.
> ```

---

### Scenario 2: Personalized Study Plan
> **Student:** "Generate a study plan for CS302 with 12 hours per week for 3 weeks before my exams."
> 
> **Assistant:**
> ```text
> 📅 Personalized Study Plan: CS302 - Design and Analysis of Algorithms
> Pacing: 12 hours/week over 3 weeks (Total Study Budget: 36 hours)
> 
> --- Week 1: Conceptual Mastery (12 hrs total | ~2.0 hrs/day) ---
>   • Unit 1: Foundations & Asymptotic Analysis
>     Key Topics: Growth of functions, Recurrence relations, Sorting algorithms
>   • Unit 2: Divide-and-Conquer & Greedy Techniques
>     Key Topics: Strassen's matrix multiplication, Fractional knapsack, Huffman coding
> 
> --- Week 2: Conceptual Mastery (12 hrs total | ~2.0 hrs/day) ---
>   • Unit 3: Dynamic Programming
>     Key Topics: 0/1 Knapsack problem, Longest Common Subsequence (LCS), Matrix chain multiplication
>   • Unit 4: Graph Algorithms & Backtracking
>     Key Topics: BFS, DFS and topological sort, Strongly connected components
> 
> --- Week 3: Final Revision & Mock Examination (12 hrs) ---
>   • Days 1-3: Revisit weak areas, flashcards, formula derivation
>   • Days 4-5: Solve 2 full-length previous year question papers under timed conditions
>   • Day 6: Final quick-reference review, rest before exam.
> ```

---

## 👨‍💻 Author & Project Info
- **Project**: AI College Information Assistant
- **Frameworks**: LangGraph, LangChain Core, FastMCP, Streamlit
- **Design Pattern**: Cyclic StateGraph, Tool Calling, Dynamic Intent Routing, Agentic Memory Checkpointing.
