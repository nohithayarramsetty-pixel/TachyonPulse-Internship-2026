import { useEffect, useState } from 'react'
import './App.css'

function App() {
  const [connectionStatus, setConnectionStatus] = useState('Connecting...')
  const [lastUpdate, setLastUpdate] = useState('--')
  const [cpuUsage, setCpuUsage] = useState('--')
  const [memoryUsage, setMemoryUsage] = useState('--')


  useEffect(() => {
    const socket = new WebSocket('ws://127.0.0.1:8000/ws/live')

    socket.onopen = () => setConnectionStatus('Connected')

    socket.onmessage = (event) => {
      const data = JSON.parse(event.data)
      setLastUpdate(data.timestamp)
      setCpuUsage(data.cpu_percent.toFixed(1))
      setMemoryUsage(data.memory_mb.toFixed(2))
    }

    socket.onclose = () => setConnectionStatus('Disconnected')

    socket.onerror = () => setConnectionStatus('Connection error')

    return () => socket.close()
  }, [])

  
    // Keep all your existing dashboard JSX here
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
          <button className="profile-button">＋ New Profile</button>
        </section>

        <section className="stats-grid">
          <div className="stat-card">
            <p>CPU Usage</p>
            <h2>{cpuUsage} %</h2>
            <span>Live system CPU usage</span>
          </div>

          <div className="stat-card">
            <p>Memory Usage</p>
            <h2>{memoryUsage} MB</h2>
            <span>Live system memory usage</span>
          </div>

          <div className="stat-card">
            <p>Samples Collected</p>
            <h2>0</h2>
            <span>Profiling not started</span>
          </div>

          <div className="stat-card">
            <p>Active Processes</p>
            <h2>0</h2>
            <span>No process attached</span>
          </div>
        </section>

        <section className="content-grid">
          <div className="panel">
            <h3>Live Profiling</h3>
            <p className="panel-description">
              Attach the profiler to a running Python process.
            </p>

            <label>Process ID (PID)</label>
            <input type="number" placeholder="Enter process ID" />

            <label>Profiling Duration (seconds)</label>
            <input type="number" placeholder="10" defaultValue="10" />

            <button className="start-button" disabled>
              Start Profiling
            </button>
            <p className="hint">
              Backend connection will be added in the next stages.
            </p>
          </div>

          <div className="panel">
            <h3>Performance Overview</h3>
            <p className="panel-description">
              Your profiling activity will appear here.
            </p>
            <div className="empty-state">
              <div className="empty-icon">⌁</div>
              <h4>No profiling data yet</h4>
              <p>Start a profiling session to view performance insights.</p>
            </div>
          </div>
        </section>

        <section className="panel recent-panel">
          <h3>Recent Profiling Sessions</h3>
          <p className="panel-description">
            Your latest profiling reports will be listed here.
          </p>
          <div className="empty-state">
            No profiling sessions available.
          </div>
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
