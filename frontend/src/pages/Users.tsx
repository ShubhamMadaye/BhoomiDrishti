import React, { useState, useEffect } from 'react';
import {
  Users as UsersIcon,
  UserPlus,
  Shield,
  ShieldCheck,
  UserX,
  X,
  Mail,
  Lock,
  User as UserIcon,
} from 'lucide-react';
import { usersApi } from '../services/api';
import { User, UserRole } from '../types';
import { useAuth } from '../context/AuthContext';

export const Users: React.FC = () => {
  const { user: currentUser, hasRole } = useAuth();
  const [users, setUsers] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);

  // Modal State
  const [showModal, setShowModal] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [formData, setFormData] = useState({
    email: '',
    full_name: '',
    password: '',
    role: 'DISTRICT_OFFICER' as UserRole,
    state_scope: 'Maharashtra',
    district_scope: 'Pune',
  });

  const fetchUsers = async () => {
    try {
      setLoading(true);
      const data = await usersApi.list();
      setUsers(data);
    } catch (err) {
      console.error('Failed to fetch users:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchUsers();
  }, []);

  const handleCreateUser = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      await usersApi.create({
        email: formData.email,
        full_name: formData.full_name,
        password: formData.password,
        role: formData.role,
        state_scope: formData.role === 'ADMIN' ? null : formData.state_scope,
        district_scope: formData.role === 'DISTRICT_OFFICER' ? formData.district_scope : null,
      });
      setShowModal(false);
      setFormData({
        email: '',
        full_name: '',
        password: '',
        role: 'DISTRICT_OFFICER',
        state_scope: 'Maharashtra',
        district_scope: 'Pune',
      });
      await fetchUsers();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to create user.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleDeactivate = async (userId: number) => {
    if (!window.confirm('Are you sure you want to deactivate this officer account?')) return;
    try {
      await usersApi.deactivate(userId);
      await fetchUsers();
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to deactivate user.');
    }
  };

  const getRoleBadge = (role: UserRole) => {
    switch (role) {
      case 'ADMIN':
        return 'bg-red-950 text-red-300 border-red-500/40 font-bold';
      case 'STATE_OFFICER':
        return 'bg-emerald-950 text-emerald-300 border-emerald-500/40 font-semibold';
      case 'DISTRICT_OFFICER':
        return 'bg-sky-950 text-sky-300 border-sky-500/40 font-semibold';
      default:
        return 'bg-slate-800 text-slate-400 border-slate-700';
    }
  };

  return (
    <div className="space-y-6">
      {/* Title */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-slate-800">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight flex items-center gap-2">
            <UsersIcon className="w-6 h-6 text-amber-500" />
            <span>Role-Based Access Control & User Management</span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Officer authorization, state/district isolation scoping, and credentials governance
          </p>
        </div>

        {hasRole('ADMIN') && (
          <button
            onClick={() => setShowModal(true)}
            className="px-4 py-2.5 rounded-lg bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-600 text-slate-950 text-xs font-bold flex items-center gap-2 shadow-lg shadow-amber-500/20"
          >
            <UserPlus className="w-4 h-4" />
            <span>Create Officer Account</span>
          </button>
        )}
      </div>

      {/* Users Table */}
      <div className="bg-slate-900/80 rounded-xl border border-slate-800 backdrop-blur-md overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="bg-slate-950/60 border-b border-slate-800 text-slate-400 font-mono text-[11px] uppercase">
                <th className="py-3 px-4 font-semibold">Officer Name & Email</th>
                <th className="py-3 px-4 font-semibold">Assigned Role</th>
                <th className="py-3 px-4 font-semibold">Jurisdiction Scope</th>
                <th className="py-3 px-4 font-semibold">Account Status</th>
                <th className="py-3 px-4 font-semibold">Created Date</th>
                <th className="py-3 px-4 font-semibold text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {loading ? (
                <tr>
                  <td colSpan={6} className="text-center py-12 text-slate-500">
                    Loading authorized users...
                  </td>
                </tr>
              ) : (
                users.map((u) => (
                  <tr key={u.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="py-3.5 px-4 font-sans">
                      <div className="font-semibold text-white">{u.full_name}</div>
                      <div className="text-[11px] text-slate-400 font-mono mt-0.5">{u.email}</div>
                    </td>
                    <td className="py-3.5 px-4">
                      <span className={`px-2 py-0.5 rounded text-[10px] border ${getRoleBadge(u.role)}`}>
                        {u.role}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-slate-300">
                      {u.district_scope ? `${u.district_scope}, ` : ''}
                      {u.state_scope || (u.role === 'ADMIN' ? 'National (Unrestricted)' : 'National')}
                    </td>
                    <td className="py-3.5 px-4">
                      <span
                        className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                          u.is_active
                            ? 'bg-emerald-950 text-emerald-300 border border-emerald-500/30'
                            : 'bg-red-950 text-red-400 border border-red-500/30'
                        }`}
                      >
                        {u.is_active ? 'ACTIVE' : 'DEACTIVATED'}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 text-slate-400 text-[11px]">
                      {new Date(u.created_at).toLocaleDateString()}
                    </td>
                    <td className="py-3.5 px-4 text-right">
                      {u.id !== currentUser?.id && u.is_active && hasRole('ADMIN') && (
                        <button
                          onClick={() => handleDeactivate(u.id)}
                          className="px-2 py-1 rounded bg-red-950/60 hover:bg-red-900/80 text-red-300 text-[10px] font-bold border border-red-500/30"
                        >
                          Deactivate
                        </button>
                      )}
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      {/* Create User Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-black/70 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-lg w-full p-6 shadow-2xl">
            <div className="flex items-center justify-between pb-3 border-b border-slate-800 mb-4">
              <h3 className="text-base font-bold text-white">Create Authorized Officer Account</h3>
              <button
                onClick={() => setShowModal(false)}
                className="p-1 rounded-lg text-slate-400 hover:text-white"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleCreateUser} className="space-y-4 text-xs">
              <div>
                <label className="block font-mono text-slate-300 mb-1">FULL NAME</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Ramesh Kulkarni, IAS"
                  value={formData.full_name}
                  onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-white"
                />
              </div>
              <div>
                <label className="block font-mono text-slate-300 mb-1">OFFICER EMAIL</label>
                <input
                  type="email"
                  required
                  placeholder="r.kulkarni@bhoomidrishti.gov.in"
                  value={formData.email}
                  onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-white font-mono"
                />
              </div>
              <div>
                <label className="block font-mono text-slate-300 mb-1">TEMPORARY PASSWORD</label>
                <input
                  type="password"
                  required
                  placeholder="••••••••••••"
                  value={formData.password}
                  onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                  className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-white font-mono"
                />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block font-mono text-slate-300 mb-1">ROLE</label>
                  <select
                    value={formData.role}
                    onChange={(e: any) => setFormData({ ...formData, role: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-white"
                  >
                    <option value="DISTRICT_OFFICER">DISTRICT_OFFICER</option>
                    <option value="STATE_OFFICER">STATE_OFFICER</option>
                    <option value="VIEWER">VIEWER</option>
                    <option value="ADMIN">ADMIN</option>
                  </select>
                </div>
                <div>
                  <label className="block font-mono text-slate-300 mb-1">STATE SCOPE</label>
                  <input
                    type="text"
                    value={formData.state_scope}
                    onChange={(e) => setFormData({ ...formData, state_scope: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-white"
                  />
                </div>
              </div>
              {formData.role === 'DISTRICT_OFFICER' && (
                <div>
                  <label className="block font-mono text-slate-300 mb-1">DISTRICT SCOPE</label>
                  <input
                    type="text"
                    value={formData.district_scope}
                    onChange={(e) => setFormData({ ...formData, district_scope: e.target.value })}
                    className="w-full px-3 py-2 bg-slate-950 border border-slate-700 rounded-lg text-white"
                  />
                </div>
              )}
              <div className="flex justify-end gap-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-4 py-2 rounded-lg bg-slate-800 text-slate-300 font-semibold"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submitting}
                  className="px-5 py-2 rounded-lg bg-gradient-to-r from-amber-500 to-amber-600 text-slate-950 font-bold disabled:opacity-50"
                >
                  {submitting ? 'Creating...' : 'Create Account'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
