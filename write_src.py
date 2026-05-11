import os

BASE = r"C:\Users\juliu\OneDrive\Desktop\bjay\tup\3rd year 2nd sem\se2-project\barangaymonitoring\frontend"
SRC = os.path.join(BASE, "src")

files = {}

# ─── vite.config.js ────────────────────────────────────────────────────────
files["../vite.config.js"] = """import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:8000',
        changeOrigin: true,
      },
    },
  },
})
"""

# ─── index.css ─────────────────────────────────────────────────────────────
files["index.css"] = """@import "tailwindcss";

*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; font-family: system-ui, -apple-system, sans-serif; }
"""

# ─── main.jsx ──────────────────────────────────────────────────────────────
files["main.jsx"] = """import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
"""

# ─── App.jsx ───────────────────────────────────────────────────────────────
files["App.jsx"] = """import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider, useAuth } from './context/AuthContext'
import Login from './pages/Login'
import AdminLayout from './layouts/AdminLayout'
import Dashboard from './pages/admin/Dashboard'
import Validate from './pages/admin/Validate'
import ReportHistory from './pages/admin/ReportHistory'
import ManageUsers from './pages/admin/ManageUsers'
import Profile from './pages/admin/Profile'

function PrivateRoute({ children }) {
  const { user, loading } = useAuth()
  if (loading) return null
  return user ? children : <Navigate to="/login" replace />
}

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/admin" element={<PrivateRoute><AdminLayout /></PrivateRoute>}>
            <Route index element={<Navigate to="dashboard" replace />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="validate" element={<Validate />} />
            <Route path="reports" element={<ReportHistory />} />
            <Route path="users" element={<ManageUsers />} />
            <Route path="profile" element={<Profile />} />
          </Route>
          <Route path="*" element={<Navigate to="/admin/dashboard" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  )
}
"""

# ─── api/axios.js ───────────────────────────────────────────────────────────
files["api/axios.js"] = """import axios from 'axios'

const api = axios.create({ baseURL: '/api' })

api.interceptors.request.use(cfg => {
  const token = localStorage.getItem('access_token')
  if (token) cfg.headers.Authorization = `Bearer ${token}`
  return cfg
})

api.interceptors.response.use(
  r => r,
  async err => {
    const original = err.config
    if (err.response?.status === 401 && !original._retry) {
      original._retry = true
      const refresh = localStorage.getItem('refresh_token')
      if (refresh) {
        try {
          const { data } = await axios.post('/api/token/refresh/', { refresh })
          localStorage.setItem('access_token', data.access)
          original.headers.Authorization = `Bearer ${data.access}`
          return api(original)
        } catch {
          localStorage.clear()
          window.location.href = '/login'
        }
      }
    }
    return Promise.reject(err)
  }
)

export default api
"""

# ─── context/AuthContext.jsx ────────────────────────────────────────────────
files["context/AuthContext.jsx"] = """import { createContext, useContext, useState, useEffect } from 'react'
import axios from 'axios'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const stored = localStorage.getItem('user')
    if (stored) setUser(JSON.parse(stored))
    setLoading(false)
  }, [])

  const login = async (username, password) => {
    const { data } = await axios.post('/api/token/', { username, password })
    localStorage.setItem('access_token', data.access)
    localStorage.setItem('refresh_token', data.refresh)
    const me = await axios.get('/api/me/', {
      headers: { Authorization: `Bearer ${data.access}` }
    })
    localStorage.setItem('user', JSON.stringify(me.data))
    setUser(me.data)
  }

  const logout = () => {
    localStorage.clear()
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => useContext(AuthContext)
"""

# ─── hooks/useClock.js ─────────────────────────────────────────────────────
files["hooks/useClock.js"] = """import { useState, useEffect } from 'react'

function ordinal(n) {
  const s = ['th', 'st', 'nd', 'rd']
  const v = n % 100
  return n + (s[(v - 20) % 10] || s[v] || s[0])
}

export default function useClock() {
  const [time, setTime] = useState('')

  useEffect(() => {
    const tick = () => {
      const now = new Date()
      const hm = now.toLocaleTimeString('en-US', { hour: 'numeric', minute: '2-digit', hour12: true })
      const day = now.toLocaleDateString('en-US', { weekday: 'long' })
      const month = now.toLocaleDateString('en-US', { month: 'long' })
      const year = now.getFullYear()
      setTime(`${hm}, ${day}, ${month} ${ordinal(now.getDate())}, ${year}`)
    }
    tick()
    const id = setInterval(tick, 1000)
    return () => clearInterval(id)
  }, [])

  return time
}
"""

# ─── layouts/AdminLayout.jsx ────────────────────────────────────────────────
files["layouts/AdminLayout.jsx"] = """import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import useClock from '../hooks/useClock'
import {
  LayoutDashboard, CheckSquare, History, Users,
  UserCircle, LogOut, ShieldCheck,
} from 'lucide-react'

const NAV = [
  { to: '/admin/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/admin/validate',  icon: CheckSquare,      label: 'Validate Tasks' },
  { to: '/admin/reports',   icon: History,           label: 'Report History' },
  { to: '/admin/users',     icon: Users,             label: 'Manage Users' },
  { to: '/admin/profile',   icon: UserCircle,        label: 'My Profile' },
]

export default function AdminLayout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const clock = useClock()

  const initials = `${user?.first_name?.[0] || ''}${user?.last_name?.[0] || ''}`
  const handleLogout = () => { logout(); navigate('/login') }

  return (
    <div className="flex h-screen overflow-hidden" style={{ backgroundColor: '#eef0ee' }}>

      {/* ── Sidebar ── */}
      <aside
        className="w-56 flex-shrink-0 flex flex-col select-none"
        style={{ backgroundColor: '#1a2b1c' }}
      >
        {/* Brand */}
        <div className="px-4 py-3 border-b" style={{ borderColor: '#263a28' }}>
          <div className="flex items-center gap-2.5">
            <div
              className="w-7 h-7 rounded flex items-center justify-center flex-shrink-0"
              style={{ backgroundColor: '#7a9e7e' }}
            >
              <ShieldCheck size={14} className="text-white" />
            </div>
            <div className="leading-tight">
              <p className="text-white text-xs font-semibold tracking-wider">BARANGAY</p>
              <p className="text-[9px] tracking-widest" style={{ color: '#7a9e7e' }}>MONITORING SYSTEM</p>
            </div>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-2 py-3 space-y-0.5 overflow-y-auto">
          <p
            className="text-[9px] font-semibold px-2 mb-2 tracking-widest uppercase"
            style={{ color: '#3d5440' }}
          >
            Navigation
          </p>
          {NAV.map(({ to, icon: Icon, label }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `flex items-center gap-2.5 px-2.5 py-2 text-xs rounded transition-all ${
                  isActive
                    ? 'text-white font-medium'
                    : 'text-gray-500 hover:text-gray-300 hover:bg-white/5'
                }`
              }
              style={({ isActive }) =>
                isActive
                  ? {
                      backgroundColor: 'rgba(122,158,126,0.18)',
                      borderLeft: '2px solid #7a9e7e',
                      paddingLeft: '8px',
                    }
                  : {}
              }
            >
              {({ isActive }) => (
                <>
                  <Icon size={14} style={isActive ? { color: '#9cb89f' } : {}} />
                  {label}
                </>
              )}
            </NavLink>
          ))}
        </nav>

        {/* User + Logout */}
        <div className="border-t p-2" style={{ borderColor: '#263a28' }}>
          <div className="flex items-center gap-2 px-2 py-1.5 mb-1">
            <div
              className="w-6 h-6 rounded flex items-center justify-center text-white text-[10px] font-semibold flex-shrink-0"
              style={{ backgroundColor: '#4a6b4e' }}
            >
              {initials}
            </div>
            <div className="min-w-0 flex-1">
              <p className="text-white text-[11px] font-medium truncate leading-tight">
                {user?.first_name} {user?.last_name}
              </p>
              <p className="text-[9px] leading-tight" style={{ color: '#5a7d5e' }}>
                {user?.is_staff ? 'Administrator' : 'Staff'}
              </p>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="w-full flex items-center gap-2 px-2.5 py-1.5 text-xs text-gray-500 hover:text-red-400 hover:bg-red-950/20 rounded transition"
          >
            <LogOut size={12} />
            Sign Out
          </button>
        </div>
      </aside>

      {/* ── Main ── */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Topbar */}
        <header className="h-9 flex-shrink-0 bg-white border-b border-gray-200 flex items-center justify-between px-5">
          <span className="text-[10px] font-semibold text-gray-400 tracking-widest">
            BARANGAY TASK MONITORING SYSTEM
          </span>
          <span className="text-[11px] text-gray-400">{clock}</span>
        </header>

        <main className="flex-1 overflow-y-auto p-5">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
"""

# ─── pages/Login.jsx ────────────────────────────────────────────────────────
files["pages/Login.jsx"] = """import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { Eye, EyeOff, ShieldCheck } from 'lucide-react'

export default function Login() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ username: '', password: '' })
  const [showPw, setShowPw] = useState(false)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      await login(form.username, form.password)
      navigate('/admin/dashboard')
    } catch {
      setError('Invalid username or password.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex" style={{ backgroundColor: '#eef0ee' }}>

      {/* Left panel */}
      <div
        className="w-72 flex-shrink-0 flex flex-col justify-between p-8"
        style={{ backgroundColor: '#1a2b1c' }}
      >
        <div>
          <div className="flex items-center gap-2.5 mb-10">
            <div
              className="w-8 h-8 rounded flex items-center justify-center flex-shrink-0"
              style={{ backgroundColor: '#7a9e7e' }}
            >
              <ShieldCheck size={16} className="text-white" />
            </div>
            <div className="leading-tight">
              <p className="text-white text-xs font-semibold tracking-wider">BARANGAY</p>
              <p className="text-[9px] tracking-widest" style={{ color: '#7a9e7e' }}>MONITORING SYSTEM</p>
            </div>
          </div>

          <h1 className="text-white text-2xl font-bold leading-snug mt-12">
            Barangay Task<br />Monitoring System
          </h1>
          <p className="mt-3 text-xs leading-relaxed" style={{ color: '#5a7d5e' }}>
            Local Government Unit — Centralized task tracking and submission
            validation platform for barangay operations.
          </p>
        </div>

        <p className="text-[10px] tracking-wider border-t pt-4" style={{ color: '#3d5440', borderColor: '#263a28' }}>
          FOR AUTHORIZED PERSONNEL ONLY
        </p>
      </div>

      {/* Right panel */}
      <div className="flex-1 flex items-center justify-center p-8">
        <div className="w-full max-w-sm">
          <div className="bg-white border border-gray-200 rounded shadow-sm overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-200 bg-gray-50">
              <h2 className="text-sm font-semibold text-gray-700">Administrator Sign In</h2>
              <p className="text-xs text-gray-400 mt-0.5">Enter your credentials to continue</p>
            </div>

            <form onSubmit={handleSubmit} className="p-6 space-y-4">
              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1.5">Username</label>
                <input
                  required
                  type="text"
                  value={form.username}
                  onChange={e => setForm({ ...form, username: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded text-sm text-gray-700 focus:outline-none focus:border-green-500 transition"
                  autoComplete="username"
                />
              </div>

              <div>
                <label className="block text-xs font-medium text-gray-600 mb-1.5">Password</label>
                <div className="flex border border-gray-300 rounded focus-within:border-green-500 transition overflow-hidden">
                  <input
                    required
                    type={showPw ? 'text' : 'password'}
                    value={form.password}
                    onChange={e => setForm({ ...form, password: e.target.value })}
                    className="flex-1 px-3 py-2 text-sm text-gray-700 focus:outline-none bg-transparent"
                    autoComplete="current-password"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPw(!showPw)}
                    className="px-3 text-gray-400 hover:text-gray-600 transition bg-transparent"
                  >
                    {showPw ? <EyeOff size={14} /> : <Eye size={14} />}
                  </button>
                </div>
              </div>

              {error && (
                <div className="px-3 py-2 bg-red-50 border border-red-200 rounded">
                  <p className="text-xs text-red-600">{error}</p>
                </div>
              )}

              <button
                type="submit"
                disabled={loading}
                className="w-full py-2 rounded text-sm text-white font-semibold tracking-wide transition hover:opacity-90 disabled:opacity-60"
                style={{ backgroundColor: '#7a9e7e' }}
              >
                {loading ? 'Signing in\u2026' : 'SIGN IN'}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  )
}
"""

# ─── pages/admin/Dashboard.jsx ──────────────────────────────────────────────
files["pages/admin/Dashboard.jsx"] = """import { useEffect, useState, useCallback } from 'react'
import api from '../../api/axios'
import { useAuth } from '../../context/AuthContext'
import { useNavigate } from 'react-router-dom'
import { Plus, AlertTriangle, ChevronRight, X } from 'lucide-react'

const STATUS_CLS = {
  pending:     'bg-yellow-50 text-yellow-700 border border-yellow-200',
  in_progress: 'bg-blue-50   text-blue-700   border border-blue-200',
  completed:   'bg-green-50  text-green-700  border border-green-200',
  failed:      'bg-red-50    text-red-700    border border-red-200',
}

function Modal({ title, sub, onClose, children }) {
  return (
    <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4" onClick={onClose}>
      <div className="bg-white rounded shadow-xl border border-gray-200 w-full max-w-md" onClick={e => e.stopPropagation()}>
        <div className="flex items-center justify-between px-5 py-3 border-b border-gray-200 bg-gray-50">
          <div>
            <p className="text-sm font-semibold text-gray-700">{title}</p>
            {sub && <p className="text-xs text-gray-400 mt-0.5">{sub}</p>}
          </div>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 transition"><X size={16} /></button>
        </div>
        <div className="p-5">{children}</div>
      </div>
    </div>
  )
}

function CreateTaskModal({ onClose, onCreated }) {
  const [form, setForm] = useState({ name: '', description: '', task_type: 'validation', total_items: 1, due_date: '' })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const submit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      await api.post('/tasks/', { ...form, due_date: form.due_date || null })
      onCreated()
      onClose()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create task.')
    } finally {
      setLoading(false)
    }
  }

  const field = (label, el) => (
    <div>
      <label className="block text-xs font-medium text-gray-600 mb-1">{label}</label>
      {el}
    </div>
  )

  const inp = (props) => (
    <input
      {...props}
      className="w-full px-3 py-2 border border-gray-300 rounded text-sm text-gray-700 focus:outline-none focus:border-green-500"
    />
  )

  return (
    <Modal title="Create New Task" onClose={onClose}>
      <form onSubmit={submit} className="space-y-3">
        {field('Task Name *', inp({ required: true, value: form.name, onChange: e => setForm({ ...form, name: e.target.value }), placeholder: 'e.g. Install tarpaulins on Block 3' }))}
        {field('Description', (
          <textarea
            rows={2}
            value={form.description}
            onChange={e => setForm({ ...form, description: e.target.value })}
            className="w-full px-3 py-2 border border-gray-300 rounded text-sm text-gray-700 focus:outline-none focus:border-green-500 resize-none"
          />
        ))}
        <div className="grid grid-cols-2 gap-3">
          {field('Task Type', (
            <select
              value={form.task_type}
              onChange={e => setForm({ ...form, task_type: e.target.value })}
              className="w-full px-3 py-2 border border-gray-300 rounded text-sm text-gray-700 focus:outline-none focus:border-green-500"
            >
              <option value="validation">Requires Proof Upload</option>
              <option value="non_validation">Manual Validation</option>
            </select>
          ))}
          {field('Total Items', inp({ type: 'number', min: 1, value: form.total_items, onChange: e => setForm({ ...form, total_items: parseInt(e.target.value) || 1 }) }))}
        </div>
        {field('Due Date / Time', inp({ type: 'datetime-local', value: form.due_date, onChange: e => setForm({ ...form, due_date: e.target.value }) }))}
        {error && <p className="text-xs text-red-500 bg-red-50 border border-red-200 rounded px-3 py-2">{error}</p>}
        <div className="flex gap-2 pt-1">
          <button type="button" onClick={onClose} className="flex-1 py-2 rounded border border-gray-300 text-xs text-gray-600 hover:bg-gray-50 transition">Cancel</button>
          <button type="submit" disabled={loading} className="flex-1 py-2 rounded text-xs text-white font-semibold transition hover:opacity-90 disabled:opacity-60" style={{ backgroundColor: '#7a9e7e' }}>
            {loading ? 'Creating\u2026' : 'Create Task'}
          </button>
        </div>
      </form>
    </Modal>
  )
}

export default function Dashboard() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [tasks, setTasks] = useState([])
  const [loading, setLoading] = useState(true)
  const [showCreate, setShowCreate] = useState(false)

  const fetchTasks = useCallback(() => {
    setLoading(true)
    api.get('/tasks/').then(r => setTasks(r.data)).finally(() => setLoading(false))
  }, [])

  useEffect(() => { fetchTasks() }, [fetchTasks])

  const now = new Date()
  const isOverdue = t => t.due_date && new Date(t.due_date) < now && t.status !== 'completed'

  const counts = {
    total:       tasks.length,
    pending:     tasks.filter(t => t.status === 'pending').length,
    in_progress: tasks.filter(t => t.status === 'in_progress').length,
    completed:   tasks.filter(t => t.status === 'completed').length,
    overdue:     tasks.filter(isOverdue).length,
  }

  const activeTasks = tasks.filter(t => t.status === 'pending' || t.status === 'in_progress')

  const hour = now.getHours()
  const greeting = hour < 12 ? 'Good morning' : hour < 17 ? 'Good afternoon' : 'Good evening'

  return (
    <div className="space-y-4">
      {/* Page header */}
      <div className="flex items-start justify-between">
        <div>
          <h1 className="text-sm font-semibold text-gray-700">Dashboard</h1>
          <p className="text-xs text-gray-400 mt-0.5">
            {greeting}, {user?.first_name || 'Admin'} &mdash;{' '}
            {now.toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
          </p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="flex items-center gap-1.5 px-3 py-1.5 text-xs text-white font-semibold rounded transition hover:opacity-90 shadow-sm"
          style={{ backgroundColor: '#7a9e7e' }}
        >
          <Plus size={13} />
          New Task
        </button>
      </div>

      {/* Stat row */}
      <div className="grid grid-cols-5 gap-3">
        {[
          { label: 'TOTAL TASKS',  value: counts.total,       color: '#374151' },
          { label: 'PENDING',      value: counts.pending,     color: '#b45309' },
          { label: 'IN PROGRESS',  value: counts.in_progress, color: '#1d4ed8' },
          { label: 'COMPLETED',    value: counts.completed,   color: '#15803d' },
          { label: 'OVERDUE',      value: counts.overdue,     color: '#b91c1c' },
        ].map(({ label, value, color }) => (
          <div key={label} className="bg-white border border-gray-200 rounded p-4">
            <p className="text-[10px] font-semibold text-gray-400 tracking-widest">{label}</p>
            <p className="text-3xl font-bold mt-1.5 tabular-nums" style={{ color }}>
              {loading ? '\u2014' : value}
            </p>
          </div>
        ))}
      </div>

      {/* Active tasks table */}
      <div className="bg-white border border-gray-200 rounded overflow-hidden">
        <div className="flex items-center justify-between px-4 py-2.5 border-b border-gray-200 bg-gray-50">
          <p className="text-[10px] font-semibold text-gray-500 tracking-widest uppercase">Active Tasks</p>
          <button
            onClick={() => navigate('/admin/validate')}
            className="flex items-center gap-1 text-xs font-medium transition hover:opacity-70"
            style={{ color: '#7a9e7e' }}
          >
            Validation Board <ChevronRight size={12} />
          </button>
        </div>

        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-200 bg-gray-50">
              {['TASK NAME', 'ASSIGNED TO', 'PROGRESS', 'DUE DATE', 'STATUS'].map(h => (
                <th key={h} className="text-left text-[10px] font-semibold text-gray-500 tracking-wider px-4 py-2">
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {loading ? (
              [1, 2, 3].map(i => (
                <tr key={i}>
                  <td colSpan={5} className="px-4 py-3">
                    <div className="h-3 bg-gray-100 rounded animate-pulse w-2/3" />
                  </td>
                </tr>
              ))
            ) : activeTasks.length === 0 ? (
              <tr>
                <td colSpan={5} className="px-4 py-8 text-center text-xs text-gray-400">
                  No active tasks at this time.
                </td>
              </tr>
            ) : (
              activeTasks.map(task => {
                const prog = task.progress || { approved: 0, total: 1 }
                const pct = Math.round((prog.approved / prog.total) * 100)
                const overdue = isOverdue(task)
                return (
                  <tr
                    key={task.id}
                    className="hover:bg-gray-50 cursor-pointer transition"
                    onClick={() => navigate('/admin/validate')}
                  >
                    <td className="px-4 py-2.5">
                      <div className="flex items-center gap-1.5">
                        <span className="text-sm text-gray-700 font-medium">{task.name}</span>
                        {overdue && <AlertTriangle size={11} className="text-red-400 flex-shrink-0" />}
                      </div>
                    </td>
                    <td className="px-4 py-2.5 text-xs text-gray-500">
                      {task.assigned_to?.map(u => `${u.first_name} ${u.last_name}`).join(', ') || '\u2014'}
                    </td>
                    <td className="px-4 py-2.5">
                      <div className="flex items-center gap-2">
                        <div className="w-20 h-1.5 bg-gray-200 rounded-full overflow-hidden">
                          <div className="h-full rounded-full transition-all" style={{ width: `${pct}%`, backgroundColor: '#7a9e7e' }} />
                        </div>
                        <span className="text-xs text-gray-500 tabular-nums">{pct}%</span>
                      </div>
                    </td>
                    <td className={`px-4 py-2.5 text-xs ${overdue ? 'text-red-500 font-semibold' : 'text-gray-500'}`}>
                      {task.due_date
                        ? new Date(task.due_date).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
                        : '\u2014'}
                    </td>
                    <td className="px-4 py-2.5">
                      <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold ${STATUS_CLS[task.status] || 'bg-gray-50 text-gray-500 border border-gray-200'}`}>
                        {task.status?.replace('_', ' ').toUpperCase()}
                      </span>
                    </td>
                  </tr>
                )
              })
            )}
          </tbody>
        </table>
      </div>

      {showCreate && <CreateTaskModal onClose={() => setShowCreate(false)} onCreated={fetchTasks} />}
    </div>
  )
}
"""

# ─── pages/admin/Validate.jsx ───────────────────────────────────────────────
files["pages/admin/Validate.jsx"] = """import { useEffect, useState, useCallback } from 'react'
import api from '../../api/axios'
import { Search, Plus, X, AlertTriangle, Clock, CheckCircle, XCircle, Image } from 'lucide-react'

const STATUS_CLS = {
  pending:     'bg-yellow-50 text-yellow-700 border border-yellow-200',
  in_progress: 'bg-blue-50   text-blue-700   border border-blue-200',
  completed:   'bg-green-50  text-green-700  border border-green-200',
  failed:      'bg-red-50    text-red-700    border border-red-200',
}

function getUrgency(task) {
  if (!task.due_date) return 'none'
  const diff = new Date(task.due_date) - new Date()
  if (diff < 0)         return 'overdue'
  if (diff < 86400000)  return 'high'
  if (diff < 259200000) return 'medium'
  return 'low'
}

const URGENCY_CLS = {
  overdue: 'bg-red-50 text-red-700 border border-red-200',
  high:    'bg-orange-50 text-orange-700 border border-orange-200',
  medium:  'bg-yellow-50 text-yellow-700 border border-yellow-200',
  low:     'bg-gray-50 text-gray-500 border border-gray-200',
  none:    '',
}
const URGENCY_LABEL = { overdue: 'OVERDUE', high: 'HIGH', medium: 'MEDIUM', low: 'LOW', none: '' }

/* ── Shared Modal shell ───────────────────────────────────────────── */
function ModalShell({ title, sub, onClose, wide, children }) {
  return (
    <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4" onClick={onClose}>
      <div
        className={`bg-white rounded shadow-xl border border-gray-200 w-full ${wide ? 'max-w-2xl' : 'max-w-md'}`}
        onClick={e => e.stopPropagation()}
      >
        <div className="flex items-center justify-between px-5 py-3 border-b border-gray-200 bg-gray-50">
          <div>
            <p className="text-sm font-semibold text-gray-700">{title}</p>
            {sub && <p className="text-xs text-gray-400 mt-0.5">{sub}</p>}
          </div>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 transition"><X size={16} /></button>
        </div>
        {children}
      </div>
    </div>
  )
}

/* ── Create Task Modal ────────────────────────────────────────────── */
function CreateTaskModal({ onClose, onCreated }) {
  const [form, setForm] = useState({ name: '', description: '', task_type: 'validation', total_items: 1, due_date: '' })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const submit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      await api.post('/tasks/', { ...form, due_date: form.due_date || null })
      onCreated()
      onClose()
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create task.')
    } finally {
      setLoading(false)
    }
  }

  const cls = 'w-full px-3 py-2 border border-gray-300 rounded text-sm text-gray-700 focus:outline-none focus:border-green-500'

  return (
    <ModalShell title="Create New Task" onClose={onClose}>
      <form onSubmit={submit} className="p-5 space-y-3">
        <div>
          <label className="block text-xs font-medium text-gray-600 mb-1">Task Name *</label>
          <input required value={form.name} onChange={e => setForm({ ...form, name: e.target.value })} className={cls} />
        </div>
        <div>
          <label className="block text-xs font-medium text-gray-600 mb-1">Description</label>
          <textarea rows={2} value={form.description} onChange={e => setForm({ ...form, description: e.target.value })} className={`${cls} resize-none`} />
        </div>
        <div className="grid grid-cols-2 gap-3">
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Task Type</label>
            <select value={form.task_type} onChange={e => setForm({ ...form, task_type: e.target.value })} className={cls}>
              <option value="validation">Requires Proof Upload</option>
              <option value="non_validation">Manual Validation</option>
            </select>
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Total Items</label>
            <input type="number" min={1} value={form.total_items} onChange={e => setForm({ ...form, total_items: parseInt(e.target.value) || 1 })} className={cls} />
          </div>
        </div>
        <div>
          <label className="block text-xs font-medium text-gray-600 mb-1">Due Date / Time</label>
          <input type="datetime-local" value={form.due_date} onChange={e => setForm({ ...form, due_date: e.target.value })} className={cls} />
        </div>
        {error && <p className="text-xs text-red-500 bg-red-50 border border-red-200 rounded px-3 py-2">{error}</p>}
        <div className="flex gap-2 pt-1">
          <button type="button" onClick={onClose} className="flex-1 py-2 rounded border border-gray-300 text-xs text-gray-600 hover:bg-gray-50">Cancel</button>
          <button type="submit" disabled={loading} className="flex-1 py-2 rounded text-xs text-white font-semibold hover:opacity-90 disabled:opacity-60 transition" style={{ backgroundColor: '#7a9e7e' }}>
            {loading ? 'Creating\u2026' : 'Create Task'}
          </button>
        </div>
      </form>
    </ModalShell>
  )
}

/* ── Task Detail Modal ────────────────────────────────────────────── */
function TaskDetailModal({ task, onClose, onRefresh }) {
  const [rejectReason, setRejectReason] = useState('')
  const [showReject, setShowReject] = useState(false)
  const [loading, setLoading] = useState('')
  const [lightbox, setLightbox] = useState(null)

  const prog = task.progress || { approved: 0, total: 1 }
  const pct = Math.round((prog.approved / prog.total) * 100)
  const urgency = getUrgency(task)
  const isOverdue = urgency === 'overdue'

  const handleApprove = async () => {
    setLoading('approve')
    try {
      await api.post(`/tasks/${task.id}/approve/`)
      onRefresh()
      onClose()
    } catch (err) {
      alert(err.response?.data?.detail || 'Approval failed.')
    } finally {
      setLoading('')
    }
  }

  const handleReject = async () => {
    if (!rejectReason.trim()) return
    setLoading('reject')
    try {
      await api.post(`/tasks/${task.id}/reject/`, { reason: rejectReason })
      onRefresh()
      onClose()
    } catch (err) {
      alert(err.response?.data?.detail || 'Rejection failed.')
    } finally {
      setLoading('')
    }
  }

  const submissions = task.submissions || []

  return (
    <>
      <ModalShell title={task.name} sub={`Task #${task.id}`} onClose={onClose} wide>
        <div className="p-5 space-y-4">

          {/* Meta row */}
          <div className="grid grid-cols-3 gap-3">
            <div className="bg-gray-50 border border-gray-200 rounded p-3">
              <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mb-1">Status</p>
              <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold ${STATUS_CLS[task.status] || ''}`}>
                {task.status?.replace('_', ' ').toUpperCase()}
              </span>
            </div>
            <div className="bg-gray-50 border border-gray-200 rounded p-3">
              <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mb-1">Progress</p>
              <p className="text-sm font-bold text-gray-700">{prog.approved} / {prog.total} items</p>
              <div className="w-full h-1 bg-gray-200 rounded-full mt-1.5 overflow-hidden">
                <div className="h-full rounded-full" style={{ width: `${pct}%`, backgroundColor: '#7a9e7e' }} />
              </div>
            </div>
            <div className="bg-gray-50 border border-gray-200 rounded p-3">
              <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mb-1">Due Date</p>
              {task.due_date ? (
                <p className={`text-xs font-semibold ${isOverdue ? 'text-red-600' : 'text-gray-700'}`}>
                  {new Date(task.due_date).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                  {isOverdue && ' \u2014 OVERDUE'}
                </p>
              ) : (
                <p className="text-xs text-gray-400">No deadline set</p>
              )}
            </div>
          </div>

          {/* Description */}
          {task.description && (
            <div>
              <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mb-1.5">Description</p>
              <p className="text-xs text-gray-600 bg-gray-50 border border-gray-200 rounded px-3 py-2 leading-relaxed">
                {task.description}
              </p>
            </div>
          )}

          {/* Assigned staff */}
          <div>
            <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mb-1.5">Assigned Staff</p>
            <div className="flex flex-wrap gap-1.5">
              {task.assigned_to?.length > 0 ? task.assigned_to.map(u => (
                <span key={u.id} className="text-xs px-2 py-0.5 rounded border border-gray-300 bg-gray-50 text-gray-700">
                  {u.first_name} {u.last_name}
                </span>
              )) : <span className="text-xs text-gray-400">No staff assigned.</span>}
            </div>
          </div>

          {/* Proof images */}
          {submissions.length > 0 && (
            <div>
              <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mb-1.5">Proof Submissions</p>
              <div className="flex flex-wrap gap-2">
                {submissions.map((sub, i) => sub.image && (
                  <button
                    key={i}
                    onClick={() => setLightbox(sub.image)}
                    className="w-20 h-20 rounded border border-gray-200 overflow-hidden hover:border-green-500 transition group"
                  >
                    <img src={sub.image} alt={`Proof ${i + 1}`} className="w-full h-full object-cover group-hover:opacity-90" />
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Reject reason input */}
          {showReject && (
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Rejection Reason *</label>
              <textarea
                rows={2}
                value={rejectReason}
                onChange={e => setRejectReason(e.target.value)}
                placeholder="Explain why this task is being rejected..."
                className="w-full px-3 py-2 border border-gray-300 rounded text-sm text-gray-700 focus:outline-none focus:border-red-400 resize-none"
              />
            </div>
          )}

          {/* Rejection note if already rejected */}
          {task.status === 'failed' && task.rejection_reason && (
            <div className="bg-red-50 border border-red-200 rounded px-3 py-2">
              <p className="text-[10px] text-red-500 font-semibold tracking-wider uppercase mb-0.5">Rejection Reason</p>
              <p className="text-xs text-red-700">{task.rejection_reason}</p>
            </div>
          )}

          {/* Actions */}
          {(task.status === 'pending' || task.status === 'in_progress') && (
            <div className="flex gap-2 pt-1 border-t border-gray-200">
              <button
                onClick={onClose}
                className="flex-1 py-2 rounded border border-gray-300 text-xs text-gray-600 hover:bg-gray-50 transition"
              >
                Close
              </button>
              {!showReject ? (
                <>
                  <button
                    onClick={() => setShowReject(true)}
                    className="flex-1 py-2 rounded border border-red-300 text-xs text-red-600 hover:bg-red-50 transition font-medium"
                  >
                    Reject
                  </button>
                  <button
                    onClick={handleApprove}
                    disabled={loading === 'approve'}
                    className="flex-1 py-2 rounded text-xs text-white font-semibold transition hover:opacity-90 disabled:opacity-60"
                    style={{ backgroundColor: '#7a9e7e' }}
                  >
                    {loading === 'approve' ? 'Approving\u2026' : 'Approve'}
                  </button>
                </>
              ) : (
                <>
                  <button
                    onClick={() => setShowReject(false)}
                    className="flex-1 py-2 rounded border border-gray-300 text-xs text-gray-600 hover:bg-gray-50 transition"
                  >
                    Cancel
                  </button>
                  <button
                    onClick={handleReject}
                    disabled={loading === 'reject' || !rejectReason.trim()}
                    className="flex-1 py-2 rounded bg-red-600 text-xs text-white font-semibold transition hover:opacity-90 disabled:opacity-60"
                  >
                    {loading === 'reject' ? 'Rejecting\u2026' : 'Confirm Reject'}
                  </button>
                </>
              )}
            </div>
          )}
        </div>
      </ModalShell>

      {/* Lightbox */}
      {lightbox && (
        <div
          className="fixed inset-0 z-[60] bg-black/85 flex items-center justify-center p-6"
          onClick={() => setLightbox(null)}
        >
          <img src={lightbox} alt="Proof" className="max-h-full max-w-full rounded object-contain shadow-2xl" />
          <button
            className="absolute top-4 right-4 text-white/70 hover:text-white transition"
            onClick={() => setLightbox(null)}
          >
            <X size={24} />
          </button>
        </div>
      )}
    </>
  )
}

/* ── Main Page ────────────────────────────────────────────────────── */
export default function Validate() {
  const [tasks, setTasks] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('active')
  const [urgencyFilter, setUrgencyFilter] = useState('all')
  const [selected, setSelected] = useState(null)
  const [showCreate, setShowCreate] = useState(false)

  const fetchTasks = useCallback(() => {
    setLoading(true)
    api.get('/tasks/').then(r => setTasks(r.data)).finally(() => setLoading(false))
  }, [])

  useEffect(() => { fetchTasks() }, [fetchTasks])

  const filtered = tasks.filter(t => {
    if (statusFilter === 'active' && t.status !== 'pending' && t.status !== 'in_progress') return false
    if (statusFilter === 'completed' && t.status !== 'completed') return false
    if (statusFilter === 'rejected' && t.status !== 'failed') return false
    const urg = getUrgency(t)
    if (urgencyFilter !== 'all' && urg !== urgencyFilter) return false
    if (search) {
      const q = search.toLowerCase()
      if (!t.name?.toLowerCase().includes(q) && !t.description?.toLowerCase().includes(q)) return false
    }
    return true
  })

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-sm font-semibold text-gray-700">Validation Board</h1>
          <p className="text-xs text-gray-400 mt-0.5">Review and validate task submissions from staff</p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="flex items-center gap-1.5 px-3 py-1.5 text-xs text-white font-semibold rounded transition hover:opacity-90 shadow-sm"
          style={{ backgroundColor: '#7a9e7e' }}
        >
          <Plus size={13} />
          New Task
        </button>
      </div>

      {/* Filter bar */}
      <div className="bg-white border border-gray-200 rounded px-4 py-3 flex items-center gap-4 flex-wrap">
        {/* Search */}
        <div className="flex items-center gap-2 flex-1 min-w-48 bg-gray-50 border border-gray-200 rounded px-3 py-1.5">
          <Search size={13} className="text-gray-400 flex-shrink-0" />
          <input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search tasks..."
            className="bg-transparent text-xs text-gray-600 outline-none w-full"
          />
          {search && (
            <button onClick={() => setSearch('')} className="text-gray-300 hover:text-gray-500 transition">
              <X size={12} />
            </button>
          )}
        </div>

        {/* Status filter */}
        <div className="flex items-center gap-1">
          {[
            { key: 'active',     label: 'Active' },
            { key: 'completed',  label: 'Validated' },
            { key: 'rejected',   label: 'Rejected' },
            { key: 'all',        label: 'All' },
          ].map(({ key, label }) => (
            <button
              key={key}
              onClick={() => setStatusFilter(key)}
              className={`px-2.5 py-1 rounded text-xs font-medium transition ${
                statusFilter === key ? 'text-white' : 'text-gray-500 border border-gray-200 bg-white hover:bg-gray-50'
              }`}
              style={statusFilter === key ? { backgroundColor: '#7a9e7e' } : {}}
            >
              {label}
            </button>
          ))}
        </div>

        {/* Urgency filter */}
        <div className="flex items-center gap-1">
          <span className="text-[10px] text-gray-400 font-semibold tracking-wider">URGENCY:</span>
          {['all', 'overdue', 'high', 'medium', 'low'].map(key => (
            <button
              key={key}
              onClick={() => setUrgencyFilter(key)}
              className={`px-2 py-0.5 rounded text-[10px] font-semibold uppercase transition ${
                urgencyFilter === key
                  ? 'text-white'
                  : `border ${URGENCY_CLS[key] || 'border-gray-200 bg-white text-gray-500'} hover:opacity-80`
              }`}
              style={urgencyFilter === key ? { backgroundColor: '#7a9e7e' } : {}}
            >
              {key}
            </button>
          ))}
        </div>

        <span className="text-xs text-gray-400 ml-auto">{filtered.length} task{filtered.length !== 1 ? 's' : ''}</span>
      </div>

      {/* Tasks table */}
      <div className="bg-white border border-gray-200 rounded overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-200 bg-gray-50">
              {['TASK NAME', 'ASSIGNED TO', 'PROGRESS', 'URGENCY', 'DUE DATE', 'STATUS'].map(h => (
                <th key={h} className="text-left text-[10px] font-semibold text-gray-500 tracking-wider px-4 py-2">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {loading ? (
              [1, 2, 3].map(i => (
                <tr key={i}>
                  <td colSpan={6} className="px-4 py-3">
                    <div className="h-3 bg-gray-100 rounded animate-pulse w-3/4" />
                  </td>
                </tr>
              ))
            ) : filtered.length === 0 ? (
              <tr>
                <td colSpan={6} className="px-4 py-10 text-center text-xs text-gray-400">
                  No tasks match the current filters.
                </td>
              </tr>
            ) : (
              filtered.map(task => {
                const prog = task.progress || { approved: 0, total: 1 }
                const pct = Math.round((prog.approved / prog.total) * 100)
                const urg = getUrgency(task)
                return (
                  <tr
                    key={task.id}
                    className="hover:bg-gray-50 cursor-pointer transition"
                    onClick={() => setSelected(task)}
                  >
                    <td className="px-4 py-2.5">
                      <span className="text-sm text-gray-700 font-medium">{task.name}</span>
                    </td>
                    <td className="px-4 py-2.5 text-xs text-gray-500 max-w-36 truncate">
                      {task.assigned_to?.map(u => `${u.first_name} ${u.last_name}`).join(', ') || '\u2014'}
                    </td>
                    <td className="px-4 py-2.5">
                      <div className="flex items-center gap-2">
                        <div className="w-16 h-1.5 bg-gray-200 rounded-full overflow-hidden">
                          <div className="h-full rounded-full" style={{ width: `${pct}%`, backgroundColor: '#7a9e7e' }} />
                        </div>
                        <span className="text-[10px] text-gray-500 tabular-nums">{prog.approved}/{prog.total}</span>
                      </div>
                    </td>
                    <td className="px-4 py-2.5">
                      {urg !== 'none' && (
                        <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold ${URGENCY_CLS[urg]}`}>
                          {URGENCY_LABEL[urg]}
                        </span>
                      )}
                    </td>
                    <td className={`px-4 py-2.5 text-xs ${urg === 'overdue' ? 'text-red-500 font-semibold' : 'text-gray-500'}`}>
                      {task.due_date
                        ? new Date(task.due_date).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
                        : '\u2014'}
                    </td>
                    <td className="px-4 py-2.5">
                      <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold ${STATUS_CLS[task.status] || 'bg-gray-50 text-gray-500 border border-gray-200'}`}>
                        {task.status?.replace('_', ' ').toUpperCase()}
                      </span>
                    </td>
                  </tr>
                )
              })
            )}
          </tbody>
        </table>
      </div>

      {selected && <TaskDetailModal task={selected} onClose={() => setSelected(null)} onRefresh={fetchTasks} />}
      {showCreate && <CreateTaskModal onClose={() => setShowCreate(false)} onCreated={fetchTasks} />}
    </div>
  )
}
"""

# ─── pages/admin/ReportHistory.jsx ──────────────────────────────────────────
files["pages/admin/ReportHistory.jsx"] = """import { useEffect, useState } from 'react'
import api from '../../api/axios'
import { Search, X, CheckCircle, XCircle, Bug, Clock } from 'lucide-react'

const TABS = [
  { key: 'validated', label: 'Validated Tasks',  icon: CheckCircle, color: 'text-green-500' },
  { key: 'rejected',  label: 'Rejected Tasks',   icon: XCircle,     color: 'text-red-500' },
  { key: 'reports',   label: 'Bug Reports',      icon: Bug,         color: 'text-orange-400' },
]

function DetailModal({ item, type, onClose }) {
  const isReport = type === 'reports'
  return (
    <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4" onClick={onClose}>
      <div className="bg-white rounded shadow-xl border border-gray-200 w-full max-w-lg" onClick={e => e.stopPropagation()}>
        <div className="flex items-center justify-between px-5 py-3 border-b border-gray-200 bg-gray-50">
          <p className="text-sm font-semibold text-gray-700">
            {isReport ? 'Bug Report Detail' : type === 'validated' ? 'Validated Task' : 'Rejected Task'}
          </p>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 transition"><X size={16} /></button>
        </div>
        <div className="p-5 space-y-3">
          {isReport ? (
            <>
              <Row label="Task"       value={`Task #${item.task}`} />
              <Row label="Reported By" value={`${item.reported_by?.first_name || ''} ${item.reported_by?.last_name || ''}`} />
              <Row label="Reason"     value={item.reason} />
              {item.details && <Row label="Details" value={item.details} />}
              <Row label="Status"     value={item.resolved ? 'Resolved' : 'Open'} />
              <Row label="Reported At" value={new Date(item.reported_at).toLocaleString()} />
            </>
          ) : (
            <>
              <Row label="Task Name"   value={item.name} />
              {item.description && <Row label="Description" value={item.description} />}
              <Row label="Status"      value={item.status} />
              <Row label="Progress"    value={`${item.progress?.approved ?? 0} / ${item.progress?.total ?? 1} items`} />
              <Row label="Assigned To" value={item.assigned_to?.map(u => `${u.first_name} ${u.last_name}`).join(', ') || '\u2014'} />
              {item.due_date && <Row label="Due Date" value={new Date(item.due_date).toLocaleDateString()} />}
              {item.status === 'failed' && item.rejection_reason && (
                <Row label="Rejection Reason" value={item.rejection_reason} highlight />
              )}
            </>
          )}
        </div>
      </div>
    </div>
  )
}

function Row({ label, value, highlight }) {
  return (
    <div className="bg-gray-50 border border-gray-200 rounded px-3 py-2">
      <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mb-0.5">{label}</p>
      <p className={`text-xs ${highlight ? 'text-red-600 font-medium' : 'text-gray-700'}`}>{value}</p>
    </div>
  )
}

export default function ReportHistory() {
  const [activeTab, setActiveTab] = useState('validated')
  const [tasks, setTasks] = useState([])
  const [bugReports, setBugReports] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [selected, setSelected] = useState(null)

  useEffect(() => {
    setLoading(true)
    Promise.all([
      api.get('/tasks/'),
      api.get('/reports/').catch(() => ({ data: [] })),
    ]).then(([t, r]) => {
      setTasks(t.data)
      setBugReports(Array.isArray(r.data) ? r.data : [])
    }).finally(() => setLoading(false))
  }, [])

  const validated = tasks.filter(t => t.status === 'completed')
  const rejected  = tasks.filter(t => t.status === 'failed')

  const getItems = () => {
    if (activeTab === 'validated') return validated
    if (activeTab === 'rejected')  return rejected
    return bugReports
  }

  const filtered = getItems().filter(item => {
    if (!search) return true
    const q = search.toLowerCase()
    return activeTab === 'reports'
      ? item.reason?.toLowerCase().includes(q) || item.details?.toLowerCase().includes(q)
      : item.name?.toLowerCase().includes(q) || item.description?.toLowerCase().includes(q)
  })

  const counts = { validated: validated.length, rejected: rejected.length, reports: bugReports.length }

  return (
    <div className="space-y-4">
      <div>
        <h1 className="text-sm font-semibold text-gray-700">Report History</h1>
        <p className="text-xs text-gray-400 mt-0.5">Historical records of validated tasks, rejections, and bug reports</p>
      </div>

      {/* Tabs */}
      <div className="flex items-center gap-1 border-b border-gray-200">
        {TABS.map(({ key, label, icon: Icon, color }) => (
          <button
            key={key}
            onClick={() => { setActiveTab(key); setSearch('') }}
            className={`flex items-center gap-1.5 px-4 py-2 text-xs font-medium border-b-2 transition -mb-px ${
              activeTab === key
                ? 'border-green-600 text-green-700'
                : 'border-transparent text-gray-500 hover:text-gray-700'
            }`}
          >
            <Icon size={13} className={activeTab === key ? 'text-green-600' : color} />
            {label}
            <span className={`text-[10px] px-1.5 py-0.5 rounded font-bold ${
              activeTab === key ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-500'
            }`}>
              {counts[key]}
            </span>
          </button>
        ))}
      </div>

      {/* Search */}
      <div className="bg-white border border-gray-200 rounded px-4 py-2.5 flex items-center gap-3">
        <div className="flex items-center gap-2 flex-1 bg-gray-50 border border-gray-200 rounded px-3 py-1.5">
          <Search size={13} className="text-gray-400 flex-shrink-0" />
          <input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search records..."
            className="bg-transparent text-xs text-gray-600 outline-none w-full"
          />
          {search && <button onClick={() => setSearch('')} className="text-gray-300 hover:text-gray-500"><X size={12} /></button>}
        </div>
        <span className="text-xs text-gray-400">{filtered.length} record{filtered.length !== 1 ? 's' : ''}</span>
      </div>

      {/* Table */}
      <div className="bg-white border border-gray-200 rounded overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-200 bg-gray-50">
              {(activeTab === 'reports'
                ? ['TASK', 'REPORTED BY', 'REASON', 'STATUS', 'DATE']
                : ['TASK NAME', 'DESCRIPTION', 'PROGRESS', 'DATE']
              ).map(h => (
                <th key={h} className="text-left text-[10px] font-semibold text-gray-500 tracking-wider px-4 py-2">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {loading ? (
              [1, 2, 3].map(i => (
                <tr key={i}>
                  <td colSpan={5} className="px-4 py-3">
                    <div className="h-3 bg-gray-100 rounded animate-pulse w-2/3" />
                  </td>
                </tr>
              ))
            ) : filtered.length === 0 ? (
              <tr>
                <td colSpan={5} className="px-4 py-10 text-center text-xs text-gray-400">
                  No records found.
                </td>
              </tr>
            ) : activeTab === 'reports' ? (
              filtered.map((item, i) => (
                <tr key={item.id || i} className="hover:bg-gray-50 cursor-pointer transition" onClick={() => setSelected(item)}>
                  <td className="px-4 py-2.5 text-xs text-gray-700">Task #{item.task}</td>
                  <td className="px-4 py-2.5 text-xs text-gray-600">
                    {item.reported_by?.first_name} {item.reported_by?.last_name}
                  </td>
                  <td className="px-4 py-2.5 text-xs text-gray-600 max-w-48 truncate">{item.reason}</td>
                  <td className="px-4 py-2.5">
                    <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold ${
                      item.resolved ? 'bg-green-50 text-green-700 border border-green-200' : 'bg-yellow-50 text-yellow-700 border border-yellow-200'
                    }`}>
                      {item.resolved ? 'RESOLVED' : 'OPEN'}
                    </span>
                  </td>
                  <td className="px-4 py-2.5 text-xs text-gray-400">
                    {new Date(item.reported_at).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                  </td>
                </tr>
              ))
            ) : (
              filtered.map((item, i) => {
                const prog = item.progress || { approved: 0, total: 1 }
                return (
                  <tr key={item.id || i} className="hover:bg-gray-50 cursor-pointer transition" onClick={() => setSelected(item)}>
                    <td className="px-4 py-2.5 text-sm text-gray-700 font-medium">{item.name}</td>
                    <td className="px-4 py-2.5 text-xs text-gray-500 max-w-48 truncate">
                      {item.description || '\u2014'}
                    </td>
                    <td className="px-4 py-2.5 text-xs text-gray-500 tabular-nums">
                      {prog.approved}/{prog.total}
                    </td>
                    <td className="px-4 py-2.5 text-xs text-gray-400">
                      {new Date(item.date_created).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                    </td>
                  </tr>
                )
              })
            )}
          </tbody>
        </table>
      </div>

      {selected && <DetailModal item={selected} type={activeTab} onClose={() => setSelected(null)} />}
    </div>
  )
}
"""

# ─── pages/admin/ManageUsers.jsx ────────────────────────────────────────────
files["pages/admin/ManageUsers.jsx"] = """import { useEffect, useState } from 'react'
import api from '../../api/axios'
import { Search, Plus, X, ChevronRight } from 'lucide-react'

function Row({ label, value }) {
  return (
    <div className="bg-gray-50 border border-gray-200 rounded px-3 py-2">
      <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mb-0.5">{label}</p>
      <p className="text-xs text-gray-700">{value || '\u2014'}</p>
    </div>
  )
}

function UserDetailModal({ user, tasks, onClose }) {
  const assigned  = tasks.filter(t => t.assigned_to?.some(u => u.id === user.id)).length
  const completed = tasks.filter(t => t.status === 'completed' && t.assigned_to?.some(u => u.id === user.id)).length
  const joinDate  = user.date_joined
    ? new Date(user.date_joined).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })
    : null

  return (
    <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4" onClick={onClose}>
      <div className="bg-white rounded shadow-xl border border-gray-200 w-full max-w-md" onClick={e => e.stopPropagation()}>
        <div className="flex items-center justify-between px-5 py-3 border-b border-gray-200 bg-gray-50">
          <div>
            <p className="text-sm font-semibold text-gray-700">{user.first_name} {user.last_name}</p>
            <p className="text-xs text-gray-400 mt-0.5">{user.is_staff ? 'Administrator' : 'Staff Member'}</p>
          </div>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 transition"><X size={16} /></button>
        </div>
        <div className="p-5 space-y-3">
          {/* Task stats */}
          <div className="grid grid-cols-2 gap-3">
            <div className="bg-gray-50 border border-gray-200 rounded p-3 text-center">
              <p className="text-2xl font-bold" style={{ color: '#7a9e7e' }}>{assigned}</p>
              <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mt-0.5">Assigned</p>
            </div>
            <div className="bg-gray-50 border border-gray-200 rounded p-3 text-center">
              <p className="text-2xl font-bold text-gray-700">{completed}</p>
              <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mt-0.5">Completed</p>
            </div>
          </div>
          <Row label="Email"       value={user.email} />
          <Row label="ID Number"   value={user.id_number} />
          <Row label="Phone"       value={user.phone_number} />
          <Row label="System Role" value={user.is_staff ? 'Administrator' : 'Staff'} />
          {joinDate && <Row label="Account Created" value={joinDate} />}
        </div>
      </div>
    </div>
  )
}

function CreateUserModal({ onClose, onCreated }) {
  const [form, setForm] = useState({ first_name: '', last_name: '', email: '', password: '', id_number: '', phone_number: '' })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const submit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      await api.post('/users/', form)
      onCreated()
      onClose()
    } catch (err) {
      setError(err.response?.data?.detail || JSON.stringify(err.response?.data) || 'Failed to create user.')
    } finally {
      setLoading(false)
    }
  }

  const cls = 'w-full px-3 py-2 border border-gray-300 rounded text-sm text-gray-700 focus:outline-none focus:border-green-500'

  return (
    <div className="fixed inset-0 z-50 bg-black/40 flex items-center justify-center p-4" onClick={onClose}>
      <div className="bg-white rounded shadow-xl border border-gray-200 w-full max-w-md" onClick={e => e.stopPropagation()}>
        <div className="flex items-center justify-between px-5 py-3 border-b border-gray-200 bg-gray-50">
          <div>
            <p className="text-sm font-semibold text-gray-700">Add Staff Member</p>
            <p className="text-xs text-gray-400 mt-0.5">Creates a standard staff account (not admin)</p>
          </div>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600 transition"><X size={16} /></button>
        </div>
        <form onSubmit={submit} className="p-5 space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">First Name *</label>
              <input required value={form.first_name} onChange={e => setForm({ ...form, first_name: e.target.value })} className={cls} />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Last Name *</label>
              <input required value={form.last_name} onChange={e => setForm({ ...form, last_name: e.target.value })} className={cls} />
            </div>
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Email Address *</label>
            <input required type="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} className={cls} />
          </div>
          <div>
            <label className="block text-xs font-medium text-gray-600 mb-1">Password *</label>
            <input required type="password" value={form.password} onChange={e => setForm({ ...form, password: e.target.value })} className={cls} />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">ID Number</label>
              <input value={form.id_number} onChange={e => setForm({ ...form, id_number: e.target.value })} className={cls} />
            </div>
            <div>
              <label className="block text-xs font-medium text-gray-600 mb-1">Phone</label>
              <input value={form.phone_number} onChange={e => setForm({ ...form, phone_number: e.target.value })} className={cls} />
            </div>
          </div>
          {error && <p className="text-xs text-red-500 bg-red-50 border border-red-200 rounded px-3 py-2">{error}</p>}
          <div className="flex gap-2 pt-1">
            <button type="button" onClick={onClose} className="flex-1 py-2 rounded border border-gray-300 text-xs text-gray-600 hover:bg-gray-50 transition">Cancel</button>
            <button type="submit" disabled={loading} className="flex-1 py-2 rounded text-xs text-white font-semibold transition hover:opacity-90 disabled:opacity-60" style={{ backgroundColor: '#7a9e7e' }}>
              {loading ? 'Creating\u2026' : 'Create Staff'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}

export default function ManageUsers() {
  const [users, setUsers] = useState([])
  const [tasks, setTasks] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [selected, setSelected] = useState(null)
  const [showCreate, setShowCreate] = useState(false)

  const fetchData = () => {
    setLoading(true)
    Promise.all([
      api.get('/users/').catch(() => ({ data: [] })),
      api.get('/tasks/'),
    ]).then(([u, t]) => {
      setUsers(u.data)
      setTasks(t.data)
    }).finally(() => setLoading(false))
  }

  useEffect(() => { fetchData() }, [])

  const filtered = users.filter(u => {
    if (!search) return true
    const q = search.toLowerCase()
    return (
      u.first_name?.toLowerCase().includes(q) ||
      u.last_name?.toLowerCase().includes(q) ||
      u.email?.toLowerCase().includes(q) ||
      u.id_number?.toLowerCase().includes(q)
    )
  })

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-sm font-semibold text-gray-700">Manage Users</h1>
          <p className="text-xs text-gray-400 mt-0.5">View and manage all staff and administrator accounts</p>
        </div>
        <button
          onClick={() => setShowCreate(true)}
          className="flex items-center gap-1.5 px-3 py-1.5 text-xs text-white font-semibold rounded transition hover:opacity-90 shadow-sm"
          style={{ backgroundColor: '#7a9e7e' }}
        >
          <Plus size={13} />
          Add Staff
        </button>
      </div>

      {/* Search */}
      <div className="bg-white border border-gray-200 rounded px-4 py-2.5 flex items-center gap-3">
        <div className="flex items-center gap-2 flex-1 bg-gray-50 border border-gray-200 rounded px-3 py-1.5">
          <Search size={13} className="text-gray-400 flex-shrink-0" />
          <input
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Search by name, email, or ID number..."
            className="bg-transparent text-xs text-gray-600 outline-none w-full"
          />
          {search && <button onClick={() => setSearch('')} className="text-gray-300 hover:text-gray-500 transition"><X size={12} /></button>}
        </div>
        <span className="text-xs text-gray-400">{filtered.length} user{filtered.length !== 1 ? 's' : ''}</span>
      </div>

      {/* User table */}
      <div className="bg-white border border-gray-200 rounded overflow-hidden">
        <table className="w-full">
          <thead>
            <tr className="border-b border-gray-200 bg-gray-50">
              {['NAME', 'EMAIL', 'ID NUMBER', 'ROLE', 'ASSIGNED', 'COMPLETED'].map(h => (
                <th key={h} className="text-left text-[10px] font-semibold text-gray-500 tracking-wider px-4 py-2">{h}</th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {loading ? (
              [1, 2, 3].map(i => (
                <tr key={i}>
                  <td colSpan={6} className="px-4 py-3">
                    <div className="h-3 bg-gray-100 rounded animate-pulse w-1/2" />
                  </td>
                </tr>
              ))
            ) : filtered.length === 0 ? (
              <tr>
                <td colSpan={6} className="px-4 py-10 text-center text-xs text-gray-400">
                  {users.length === 0 ? 'No users found.' : 'No users match your search.'}
                </td>
              </tr>
            ) : (
              filtered.map(u => {
                const assigned  = tasks.filter(t => t.assigned_to?.some(a => a.id === u.id)).length
                const completed = tasks.filter(t => t.status === 'completed' && t.assigned_to?.some(a => a.id === u.id)).length
                return (
                  <tr key={u.id} className="hover:bg-gray-50 cursor-pointer transition" onClick={() => setSelected(u)}>
                    <td className="px-4 py-2.5">
                      <div className="flex items-center gap-2.5">
                        <div
                          className="w-6 h-6 rounded flex items-center justify-center text-white text-[10px] font-bold flex-shrink-0"
                          style={{ backgroundColor: '#7a9e7e' }}
                        >
                          {u.first_name?.[0]}{u.last_name?.[0]}
                        </div>
                        <span className="text-sm text-gray-700 font-medium">{u.first_name} {u.last_name}</span>
                      </div>
                    </td>
                    <td className="px-4 py-2.5 text-xs text-gray-500">{u.email}</td>
                    <td className="px-4 py-2.5 text-xs text-gray-500">{u.id_number || '\u2014'}</td>
                    <td className="px-4 py-2.5">
                      <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold border ${
                        u.is_staff
                          ? 'bg-purple-50 text-purple-700 border-purple-200'
                          : 'bg-blue-50 text-blue-700 border-blue-200'
                      }`}>
                        {u.is_staff ? 'ADMIN' : 'STAFF'}
                      </span>
                    </td>
                    <td className="px-4 py-2.5 text-sm text-gray-700 font-semibold tabular-nums">{assigned}</td>
                    <td className="px-4 py-2.5 text-sm font-semibold tabular-nums" style={{ color: '#7a9e7e' }}>{completed}</td>
                  </tr>
                )
              })
            )}
          </tbody>
        </table>
      </div>

      {selected && <UserDetailModal user={selected} tasks={tasks} onClose={() => setSelected(null)} />}
      {showCreate && <CreateUserModal onClose={() => setShowCreate(false)} onCreated={fetchData} />}
    </div>
  )
}
"""

# ─── pages/admin/Profile.jsx ────────────────────────────────────────────────
files["pages/admin/Profile.jsx"] = """import { useState, useRef } from 'react'
import { useAuth } from '../../context/AuthContext'
import api from '../../api/axios'
import { Camera, Eye, EyeOff, CheckCircle, AlertCircle, Edit2, Save, X } from 'lucide-react'

export default function Profile() {
  const { user } = useAuth()

  const roleKey   = `barangay_role_${user?.id}`
  const avatarKey = `profile_avatar_${user?.id}`

  const [role,        setRole]        = useState(() => localStorage.getItem(roleKey) || '')
  const [editingRole, setEditingRole] = useState(false)
  const [roleInput,   setRoleInput]   = useState(role)
  const [avatarSrc,   setAvatarSrc]   = useState(() => localStorage.getItem(avatarKey) || null)
  const fileRef = useRef(null)

  const saveRole = () => {
    localStorage.setItem(roleKey, roleInput)
    setRole(roleInput)
    setEditingRole(false)
  }

  const handleAvatar = (e) => {
    const file = e.target.files[0]
    if (!file) return
    const reader = new FileReader()
    reader.onload = (ev) => {
      localStorage.setItem(avatarKey, ev.target.result)
      setAvatarSrc(ev.target.result)
    }
    reader.readAsDataURL(file)
  }

  const [pwForm,    setPwForm]    = useState({ old_password: '', new_password: '', confirm_password: '' })
  const [pwShow,    setPwShow]    = useState({ old: false, new: false, confirm: false })
  const [pwLoading, setPwLoading] = useState(false)
  const [pwMsg,     setPwMsg]     = useState(null)

  const handlePwSubmit = async (e) => {
    e.preventDefault()
    if (pwForm.new_password !== pwForm.confirm_password) {
      setPwMsg({ type: 'error', text: 'New passwords do not match.' })
      return
    }
    setPwLoading(true)
    setPwMsg(null)
    try {
      await api.post('/change-password/', {
        old_password: pwForm.old_password,
        new_password: pwForm.new_password,
      })
      setPwMsg({ type: 'success', text: 'Password changed successfully.' })
      setPwForm({ old_password: '', new_password: '', confirm_password: '' })
    } catch (err) {
      const detail = err.response?.data?.detail || err.response?.data?.old_password?.[0] || 'Failed to change password.'
      setPwMsg({ type: 'error', text: detail })
    } finally {
      setPwLoading(false)
    }
  }

  if (!user) return null

  const initials = `${user.first_name?.[0] || ''}${user.last_name?.[0] || ''}`
  const cls = 'w-full px-3 py-2 border border-gray-300 rounded text-sm text-gray-700 focus:outline-none focus:border-green-500'

  const InfoRow = ({ label, value }) => (
    <div className="bg-gray-50 border border-gray-200 rounded px-3 py-2">
      <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mb-0.5">{label}</p>
      <p className="text-xs text-gray-700">{value || '\u2014'}</p>
    </div>
  )

  return (
    <div className="space-y-4 max-w-2xl">
      <div>
        <h1 className="text-sm font-semibold text-gray-700">My Profile</h1>
        <p className="text-xs text-gray-400 mt-0.5">View and manage your account details</p>
      </div>

      {/* Profile card */}
      <div className="bg-white border border-gray-200 rounded overflow-hidden">
        <div className="h-14" style={{ background: 'linear-gradient(135deg, #1a2b1c, #7a9e7e)' }} />
        <div className="px-5 pb-5">
          <div className="-mt-7 mb-4 flex items-end gap-3">
            <div className="relative flex-shrink-0">
              {avatarSrc ? (
                <img src={avatarSrc} alt="Avatar" className="w-14 h-14 rounded border-2 border-white shadow-md object-cover" />
              ) : (
                <div
                  className="w-14 h-14 rounded border-2 border-white shadow-md flex items-center justify-center text-white text-lg font-bold"
                  style={{ backgroundColor: '#7a9e7e' }}
                >
                  {initials}
                </div>
              )}
              <button
                onClick={() => fileRef.current?.click()}
                className="absolute -bottom-1 -right-1 w-5 h-5 rounded bg-white border border-gray-300 shadow flex items-center justify-center hover:bg-gray-50 transition"
                title="Change photo"
              >
                <Camera size={10} className="text-gray-500" />
              </button>
              <input ref={fileRef} type="file" accept="image/*" className="hidden" onChange={handleAvatar} />
            </div>
            <div className="mb-1">
              <p className="text-base font-semibold text-gray-800">{user.first_name} {user.last_name}</p>
              <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold border ${
                user.is_staff
                  ? 'bg-purple-50 text-purple-700 border-purple-200'
                  : 'bg-blue-50 text-blue-700 border-blue-200'
              }`}>
                {user.is_staff ? 'ADMINISTRATOR' : 'STAFF'}
              </span>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-2.5">
            <InfoRow label="Email"    value={user.email} />
            <InfoRow label="ID Number" value={user.id_number} />
            <InfoRow label="Phone"    value={user.phone_number} />

            {/* Barangay Role */}
            <div className="bg-gray-50 border border-gray-200 rounded px-3 py-2">
              <p className="text-[10px] text-gray-400 font-semibold tracking-wider uppercase mb-0.5">Barangay Role</p>
              {editingRole ? (
                <div className="flex items-center gap-1.5 mt-0.5">
                  <input
                    value={roleInput}
                    onChange={e => setRoleInput(e.target.value)}
                    className="flex-1 text-xs text-gray-700 bg-white border border-gray-300 rounded px-2 py-0.5 focus:outline-none focus:border-green-500 min-w-0"
                    placeholder="e.g. Treasurer"
                    autoFocus
                  />
                  <button onClick={saveRole} className="text-green-600 hover:text-green-700 transition"><Save size={12} /></button>
                  <button onClick={() => { setEditingRole(false); setRoleInput(role) }} className="text-gray-400 hover:text-gray-600 transition"><X size={12} /></button>
                </div>
              ) : (
                <div className="flex items-center gap-1.5">
                  <p className="text-xs text-gray-700 truncate flex-1">{role || <span className="text-gray-400 italic">Not set</span>}</p>
                  <button onClick={() => { setRoleInput(role); setEditingRole(true) }} className="text-gray-300 hover:text-green-500 transition flex-shrink-0"><Edit2 size={11} /></button>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Change password */}
      <div className="bg-white border border-gray-200 rounded overflow-hidden">
        <div className="px-5 py-3 border-b border-gray-200 bg-gray-50">
          <p className="text-sm font-semibold text-gray-700">Change Password</p>
          <p className="text-xs text-gray-400 mt-0.5">Update your login password</p>
        </div>
        <form onSubmit={handlePwSubmit} className="p-5 space-y-3">
          {[
            { key: 'old_password',     label: 'Current Password',     showKey: 'old' },
            { key: 'new_password',     label: 'New Password',         showKey: 'new' },
            { key: 'confirm_password', label: 'Confirm New Password', showKey: 'confirm' },
          ].map(({ key, label, showKey }) => (
            <div key={key}>
              <label className="block text-xs font-medium text-gray-600 mb-1">{label}</label>
              <div className="flex border border-gray-300 rounded focus-within:border-green-500 transition overflow-hidden">
                <input
                  type={pwShow[showKey] ? 'text' : 'password'}
                  value={pwForm[key]}
                  onChange={e => setPwForm(p => ({ ...p, [key]: e.target.value }))}
                  className="flex-1 px-3 py-2 text-sm text-gray-700 focus:outline-none bg-transparent"
                  required
                />
                <button
                  type="button"
                  onClick={() => setPwShow(s => ({ ...s, [showKey]: !s[showKey] }))}
                  className="px-3 text-gray-400 hover:text-gray-600 transition"
                >
                  {pwShow[showKey] ? <EyeOff size={14} /> : <Eye size={14} />}
                </button>
              </div>
            </div>
          ))}

          {pwMsg && (
            <div className={`flex items-center gap-2 px-3 py-2 rounded border text-xs ${
              pwMsg.type === 'success'
                ? 'bg-green-50 border-green-200 text-green-700'
                : 'bg-red-50 border-red-200 text-red-600'
            }`}>
              {pwMsg.type === 'success' ? <CheckCircle size={13} /> : <AlertCircle size={13} />}
              {pwMsg.text}
            </div>
          )}

          <button
            type="submit"
            disabled={pwLoading}
            className="w-full py-2 rounded text-xs text-white font-semibold transition hover:opacity-90 disabled:opacity-60"
            style={{ backgroundColor: '#7a9e7e' }}
          >
            {pwLoading ? 'Updating\u2026' : 'Update Password'}
          </button>
        </form>
      </div>
    </div>
  )
}
"""

# ─── Write all files ────────────────────────────────────────────────────────
for relpath, content in files.items():
    fullpath = os.path.join(SRC, relpath)
    os.makedirs(os.path.dirname(fullpath), exist_ok=True)
    with open(fullpath, 'w', encoding='utf-8', newline='\n') as f:
        f.write(content.lstrip('\n'))
    print(f'Written: {relpath}')

print('\nAll files written successfully!')
