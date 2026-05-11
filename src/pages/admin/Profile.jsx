import { useState, useRef } from 'react'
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
      <p className="text-xs text-gray-700">{value || '—'}</p>
    </div>
  )

  return (
    <div className="space-y-4 max-w-2xl w-full">
      <div>
        <h1 className="text-sm font-semibold text-gray-700">My Profile</h1>
        <p className="text-xs text-gray-400 mt-0.5">View and manage your account details</p>
      </div>

      {/* profile */}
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

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <InfoRow label="Email"    value={user.email} />
            <InfoRow label="ID Number" value={user.id_number} />
            <InfoRow label="Phone"    value={user.phone_number} />

            {/* barangay role */}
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

      {/* change pass */}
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
            {pwLoading ? 'Updating…' : 'Update Password'}
          </button>
        </form>
      </div>
    </div>
  )
}
