# TachyonPulse – Production Python Profiler

## 1. Introduction

TachyonPulse is a Python performance profiling project developed as part of the Infotact Python Development Internship.

It is designed to help developers monitor running Python applications, collect performance statistics, identify bottlenecks, and understand application behavior through profiling reports.

The project combines an external Python sampling engine, a FastAPI backend, and a React-based dashboard to provide profiling and real-time process monitoring.

## 2. Project Objectives

- Monitor running Python processes.
- Collect performance profiling samples.
- Track CPU and memory usage.
- Identify performance bottlenecks in Python applications.
- Generate HTML flamegraph reports.
- Provide a simple dashboard for monitoring and profiling.

## 3. Key Features

- **Live Process Monitoring:** Displays real-time CPU and memory usage.
- **PID-Based Monitoring:** Allows users to select a running process using its Process ID.
- **Python Profiling:** Collects profiling samples from running Python applications using the external sampling engine.
- **Flamegraph Generation:** Generates HTML profiling reports to help visualize performance hotspots.
- **Profiling Statistics:** Displays samples collected, sampling rate, error rate, and other profiling information.
- **FastAPI Backend:** Provides API endpoints for profiling operations and process monitoring.
- **React Dashboard:** Provides an interactive interface for users.
- **WebSocket Integration:** Supports real-time process metric updates.
- **Async-Aware Profiling:** Includes support for profiling asynchronous Python workloads.
- **Differential Profiling:** Includes functionality for comparing profiling results against a baseline.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.15 | Core profiling implementation |
| FastAPI | Backend API |
| React | Frontend dashboard |
| Vite | Frontend development and build tool |
| WebSockets | Real-time communication |
| psutil | Process and system monitoring |
| HTML and CSS | Dashboard presentation |
| Git and GitHub | Version control and project management |

## 5. Project Architecture

The project consists of three major components:

### 5.1 External Sampling Engine

The sampling engine attaches to a running Python process and collects profiling samples. The collected information is used to analyze application performance and generate profiling reports.

### 5.2 FastAPI Backend

The backend manages profiling requests, executes the profiling process, collects statistics, and provides API endpoints for the frontend.

### 5.3 React Frontend

The frontend provides a dashboard where users can enter a process ID, specify profiling duration, monitor system metrics, start profiling, and access generated reports.

## 6. Project Setup and Installation

### Step 1: Clone the repository

```bash
git clone https://github.com/nohithayarramsetty-pixel/TachyonPulse-Internship-2026.git
cd TachyonPulse-Internship-2026
```

### Step 2: Create and activate the Python environment

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install Python dependencies

```powershell
pip install -r requirements.txt
```

### Step 4: Start the FastAPI backend

From the project root directory:

```powershell
python -m uvicorn api:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### Step 5: Install frontend dependencies

Open a separate terminal and navigate to the frontend directory:

```powershell
cd frontend
npm install
```

### Step 6: Start the frontend dashboard

```powershell
npm run dev
```

Dashboard URL:

`http://localhost:5173`

## 7. How to Use TachyonPulse

1. Start the FastAPI backend.
2. Start the React frontend.
3. Open the TachyonPulse dashboard.
4. Start a Python application that you want to profile.
5. Identify the running application's Process ID (PID).
6. Enter the PID in the dashboard.
7. Specify the profiling duration.
8. Start live process monitoring.
9. Start the profiling session.
10. Review the collected profiling statistics.
11. Open the generated HTML flamegraph report to inspect performance hotspots.

## 8. API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API home |
| GET | `/health` | Backend health check |
| POST | `/profile` | Start a profiling session |
| GET | `/reports/{filename}` | Access generated profiling reports |
| WebSocket | `/ws/live` | Receive live process monitoring metrics |

## 9. Expected Output

After a successful profiling session, TachyonPulse provides:

- Profiling completion status.
- Target Process ID.
- Profiling duration.
- Number of samples collected.
- Sampling rate.
- Error rate.
- Generated HTML flamegraph report.

These results help developers understand where their Python applications spend execution time and identify potential performance bottlenecks.

## 10. Project Benefits

- Helps developers understand Python application performance.
- Makes performance monitoring easier through a dashboard.
- Provides profiling statistics for performance analysis.
- Supports visualization through HTML flamegraphs.
- Combines backend profiling operations with frontend monitoring.
- Helps identify potential optimization opportunities.

## 11. Future Enhancements

- Improve compatibility across supported Python versions.
- Add advanced profiling filters.
- Improve profiling report visualization.
- Add historical profiling session management.
- Enhance comparison of profiling results.
- Improve error handling and user feedback.

## 12. Developer Information

**Project Name:** TachyonPulse – Production Python Profiler

**Internship:** Infotact Python Development Internship

**Project Type:** Individual Python Development Project

**Repository:** [TachyonPulse – GitHub](https://github.com/nohithayarramsetty-pixel/TachyonPulse-Internship-2026)

## 13. Conclusion

TachyonPulse provides a practical approach to Python performance profiling by combining process monitoring, sampling, profiling statistics, and flamegraph visualization.

The project demonstrates the integration of Python profiling capabilities with a FastAPI backend and a React-based dashboard to help developers analyze application performance.
## 14. Testing and Validation – January 2, 2027

The following tests were performed to validate the TachyonPulse profiler and dashboard.

### 14.1 Profiling Duration Tests

| Test Duration | Samples Captured | Result |
|---|---:|---|
| 5 seconds | 5,000 | Passed |
| 10 seconds | 10,000 | Passed |
| 15 seconds | 15,000 | Passed |

All three tests successfully generated HTML flamegraph reports.

### 14.2 Process Error Handling

- Tested an invalid Process ID (999999).
- Tested a process that had already stopped.
- The profiler correctly detected both missing processes and displayed clear error messages.

### 14.3 Python Syntax Validation

Successfully compiled the following Python files using `py_compile`:

- api.py
- main.py
- profiler.py
- profile_workload.py
- test_pid.py

### 14.4 Frontend Production Build

Executed `npm run build` successfully.

- Build tool: Vite 8.4.4
- Modules transformed: 17
- Build time: 831 ms
- Build result: Successful

### 14.5 Version Control Verification

Verified that the local main branch was synchronized with the remote GitHub repository and the working tree was clean before documenting these test results.