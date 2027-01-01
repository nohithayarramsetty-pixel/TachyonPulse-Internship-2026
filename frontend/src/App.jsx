
import { useEffect, useState } from 'react'
import './App.css'

const API_URL = 'http://127.0.0.1:8000'

function App() {
  const [connectionStatus, setConnectionStatus] = useState('Connecting...')
  const [lastUpdate, setLastUpdate] = useState('--')

  const [cpuUsage, setCpuUsage] = useState('--')
  const [memoryUsage, setMemoryUsage] = useState('--')

  const [pid, setPid] = useState('')
  const [duration, setDuration] = useState('10')

  const [monitoredPid, setMonitoredPid] = useState('')
  const [monitorError, setMonitorError] = useState('')

  const [profiling, setProfiling] = useState(false)
  const [profilingStatus, setProfilingStatus] = useState('')
  const [reportUrl, setReportUrl] = useState('')
  const [reportError, setReportError] = useState('')
  const [profileStats, setProfileStats] = useState(null)
  const [profilingSessions, setProfilingSessions] = useState(() => {
  try {
    const savedSessions = localStorage.getItem('tachyonPulseProfilingSessions')
    return savedSessions ? JSON.parse(savedSessions) : []
  } catch {
    return []
  }
})
// Save profiling sessions whenever history changes
useEffect(() => {
  localStorage.setItem(
    'tachyonPulseProfilingSessions',
    JSON.stringify(profilingSessions)
  )
}, [profilingSessions])
  // Live system and process monitoring
  useEffect(() => {
    const url = monitoredPid
      ? `${API_URL.replace('http', 'ws')}/ws/live?pid=${monitoredPid}`
      : 'ws://127.0.0.1:8000/ws/live'

    const socket = new WebSocket(url)

    setConnectionStatus('Connecting...')
    setCpuUsage('--')
    setMemoryUsage('--')
    setMonitorError('')

    socket.onopen = () => {
      setConnectionStatus('Connected')
    }

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data)

      if (data.status === 'error') {
        setMonitorError(data.message)
        setConnectionStatus('Monitoring error')
        socket.close()
        return
      }

      setLastUpdate(data.timestamp)
      setCpuUsage(data.cpu_percent.toFixed(1))
      setMemoryUsage(data.memory_mb.toFixed(2))
    }

    socket.onclose = () => {
      setConnectionStatus((current) =>
        current === 'Monitoring error'
          ? current
          : 'Disconnected'
      )
    }

    socket.onerror = () => {
      setConnectionStatus('Connection error')
    }

    return () => socket.close()
  }, [monitoredPid])

  // Validate and start live monitoring
  const handleStartMonitoring = () => {
    const processId = Number(pid)

    if (!Number.isInteger(processId) || processId <= 0) {
      setMonitorError('Enter a valid positive process ID.')
      return
    }

    setMonitorError('')
    setMonitoredPid(String(processId))
  }

  // Stop monitoring and return to system metrics
  const handleStopMonitoring = () => {
    setMonitoredPid('')
    setPid('')
    setMonitorError('')
  }

  // Start actual Python profiling through FastAPI
  const handleStartProfiling = async () => {
    const processId = Number(pid)
    const profileDuration = Number(duration)

    if (!Number.isInteger(processId) || processId <= 0) {
      setReportError('Enter a valid process ID.')
      return
    }

    if (
      !Number.isInteger(profileDuration) ||
      profileDuration < 1 ||
      profileDuration > 300
    ) {
      setReportError('Duration must be between 1 and 300 seconds.')
      return
    }

    setProfiling(true)
    setProfilingStatus('Profiling is running...')
    setMonitoredPid(String(processId))
    setReportError('')
    setReportUrl('')

    try {
      // Generate a unique report filename for every session
      const outputFile = `profile_${Date.now()}.html`

      const response = await fetch(`${API_URL}/profile`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          pid: processId,
          duration: profileDuration,
          flamegraph: true,
          output_file: outputFile,
          async_aware: false,
          async_mode: 'all',
          native: false
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || 'Profiling request failed.'
        )
      }

      if (!data.success || !data.output_file) {
        throw new Error(
          data.stderr ||
          data.stdout ||
          'Profiler could not generate the report.'
        )
      }

      const url =
        `${API_URL}/reports/${encodeURIComponent(data.output_file)}`

      setProfileStats(data.statistics)
      setReportUrl(url)

      // Add successful profiling session to history
      const newSession = {
        id: Date.now(),
        pid: processId,
        duration: profileDuration,
        samples: data.statistics?.samples_collected ?? 0,
        sampleRate: data.statistics?.sample_rate ?? 0,
        reportUrl: url,
        timestamp: new Date().toLocaleString()
      }

      setProfilingSessions((previousSessions) => [
        newSession,
        ...previousSessions
      ])

      setProfilingStatus('Profiling completed successfully!')
    } catch (error) {
      setProfilingStatus('Profiling failed.')
      setReportError(error.message)
    } finally {
      setProfiling(false)
    }
  }

  return (
    <div className="dashboard">

      <aside className="sidebar">
        <h2 className="logo">⚡ TachyonPulse</h2>

        <p className="menu-title">MONITORING</p>
        <div className="menu active">▦ Dashboard</div>
        <div className="menu">◉ Live Profiling</div>
        <div className="menu">⌁ Flamegraphs</div>
        <div className="menu">◷ Snapshots</div>

        <p className="menu-title">SYSTEM</p>
        <div className="menu">⚙ Settings</div>

        <div className="sidebar-bottom">
          <span className="status-dot"></span>
          Profiler Ready
        </div>
      </aside>

      <main className="main-content">

        <header className="topbar">
          <div>
            <h1>Dashboard</h1>
            <p>Monitor application performance in real time.</p>
          </div>

          <div className="connection">
            <span className="status-dot"></span>
            {connectionStatus}
          </div>
        </header>

        <section className="welcome">
          <div>
            <h2>Welcome to TachyonPulse</h2>
            <p>Production profiling and performance insights.</p>
          </div>

          <button
            className="profile-button"
            onClick={() => {
              document.getElementById('pid-input')?.focus()
            }}
          >
            + New Profile
          </button>
        </section>

        {/* Live metrics */}
        <section className="stats-grid">

          <div className="stat-card">
            <p>CPU Usage</p>
            <h2>{cpuUsage} %</h2>
            <span>
              {monitoredPid
                ? `Process PID: ${monitoredPid}`
                : 'Live system CPU usage'}
            </span>
          </div>

          <div className="stat-card">
            <p>Memory Usage</p>
            <h2>{memoryUsage} MB</h2>
            <span>
              {monitoredPid
                ? `Process PID: ${monitoredPid}`
                : 'Live system memory usage'}
            </span>
          </div>

          <div className="stat-card">
            <p>Samples Collected</p>
            <h2>
              {profileStats
                ? profileStats.samples_collected.toLocaleString()
                : '--'}
            </h2>
            <span>
              {profileStats
                ? `${profileStats.sample_rate} samples/sec`
                : 'Run a profiling session to collect samples'}
            </span>
          </div>

          <div className="stat-card">
            <p>Active Processes</p>
            <h2>{monitoredPid ? '1' : '0'}</h2>
            <span>
              {monitoredPid
                ? `Monitoring PID ${monitoredPid}`
                : 'No process attached'}
            </span>
          </div>

        </section>

        {/* Profiling and monitoring */}
        <section className="content-grid">

          <div className="panel">

            <h3>Live Profiling</h3>

            <p className="panel-description">
              Attach the profiler to a running Python process.
            </p>

            <label>Process ID (PID)</label>

            <input
              id="pid-input"
              type="number"
              placeholder="Enter process ID"
              value={pid}
              min="1"
              onChange={(e) => setPid(e.target.value)}
            />

            <label>Profiling Duration (seconds)</label>

            <input
              type="number"
              min="1"
              max="300"
              value={duration}
              onChange={(e) => setDuration(e.target.value)}
            />

            <button
              className="start-button"
              onClick={handleStartMonitoring}
              disabled={!pid.trim() || Number(pid) <= 0}
            >
              Monitor Process
            </button>

            {monitoredPid && (
              <button
                className="start-button"
                onClick={handleStopMonitoring}
              >
                Stop Monitoring
              </button>
            )}

            {monitorError && (
              <p className="hint" style={{ color: 'red' }}>
                {monitorError}
              </p>
            )}

            <button
              className="start-button"
              onClick={handleStartProfiling}
              disabled={profiling || !pid.trim() || Number(pid) <= 0}
            >
              {profiling ? 'Profiling...' : 'Start Profiling'}
            </button>

            {profilingStatus && (
              <p className="hint">{profilingStatus}</p>
            )}

            {reportError && (
              <p className="hint" style={{ color: 'red' }}>
                {reportError}
              </p>
            )}

            {reportUrl && (
              <p className="hint">
                <a
                  href={reportUrl}
                  target="_blank"
                  rel="noreferrer"
                >
                  Open HTML Flamegraph Report
                </a>
              </p>
            )}

            <p className="hint">
              Monitor live metrics or start a profiling session.
            </p>

          </div>

          <div className="panel">

            <h3>Performance Overview</h3>

            <p className="panel-description">
              Your profiling activity will appear here.
            </p>

            <div className="empty-state">

              <div className="empty-icon">⌁</div>

              <h4>
                {reportUrl
                  ? 'Flamegraph Generated'
                  : monitoredPid
                    ? 'Process Monitoring Active'
                    : 'No profiling data yet'}
              </h4>

              <p>
                {reportUrl
                  ? 'Your profiling report is ready to open.'
                  : monitoredPid
                    ? `Collecting live metrics for PID ${monitoredPid}.`
                    : 'Enter a process ID to begin monitoring.'}
              </p>

            </div>

          </div>

        </section>

        {/* Profiling report */}
        {reportUrl && (
          <section className="panel recent-panel">
            <h3>Generated Profiling Report</h3>

            <p className="panel-description">
              Your HTML flamegraph has been generated.
            </p>

            <a
              href={reportUrl}
              target="_blank"
              rel="noreferrer"
            >
              View Flamegraph
            </a>
          </section>
        )}

        {/* Recent profiling sessions */}
        <section className="panel recent-panel">
          <h3>Recent Profiling Sessions</h3>

          <p className="panel-description">
            Your latest profiling reports will be listed here.
          </p>

          {profilingSessions.length === 0 ? (
            <div className="empty-state">
              No profiling session history is stored yet.
            </div>
          ) : (
            <div className="session-list">

              {profilingSessions.map((session) => (
                <div
                  className="session-card"
                  key={session.id}
                >
                  <h4>Profiling Session</h4>

                  <p>
                    <strong>Process ID:</strong> {session.pid}
                  </p>

                  <p>
                    <strong>Duration:</strong> {session.duration} seconds
                  </p>

                  <p>
                    <strong>Samples:</strong>{' '}
                    {Number(session.samples).toLocaleString()}
                  </p>

                  <p>
                    <strong>Sampling Rate:</strong>{' '}
                    {Number(session.sampleRate).toFixed(2)} samples/sec
                  </p>

                  <p>
                    <strong>Completed:</strong> {session.timestamp}
                  </p>

                  <a
                    href={session.reportUrl}
                    target="_blank"
                    rel="noreferrer"
                  >
                    Open Flamegraph Report
                  </a>
                </div>
              ))}

            </div>
          )}
        </section>

        <footer>
          TachyonPulse · Production Performance Profiler
          <p>Last updated: {lastUpdate}</p>
        </footer>

      </main>
    </div>
  )
}

export default App
