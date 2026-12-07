import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../../api/client';
import { ArrowLeft, UserPlus, Key, Copy, Check, ShieldAlert, CheckCircle2, XCircle } from 'lucide-react';

export const ManageManagers = () => {
  const [managers, setManagers] = useState([]);
  const [spaces, setSpaces] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [createdCredential, setCreatedCredential] = useState(null);

  // New Manager Form State
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [selectedSpaceId, setSelectedSpaceId] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [copied, setCopied] = useState(false);

  const fetchData = async () => {
    try {
      const [mgrRes, spcRes] = await Promise.all([
        api.get('/admin/managers'),
        api.get('/admin/spaces')
      ]);
      setManagers(mgrRes.data);
      setSpaces(spcRes.data);
    } catch (err) {
      console.error('Failed to load manager data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleCreateManager = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);

    try {
      const res = await api.post('/admin/managers', {
        username,
        password: password || null,
        space_id: selectedSpaceId ? parseInt(selectedSpaceId) : null,
        role: 'SPACE_MANAGER'
      });

      setCreatedCredential(res.data);
      setShowCreateModal(false);
      setUsername('');
      setPassword('');
      setSelectedSpaceId('');
      fetchData();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create Manager account.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleToggleActive = async (manager) => {
    try {
      await api.put(`/admin/managers/${manager.id}`, {
        is_active: !manager.is_active
      });
      fetchData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to update Manager status.');
    }
  };

  const copyCredentials = () => {
    if (!createdCredential) return;
    const text = `StudentHub Manager Credentials:\nUsername: ${createdCredential.user.username}\nPassword: ${createdCredential.temporary_password}`;
    navigator.clipboard.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (loading) {
    return <div className="container page-section empty-state">Loading Manager Accounts...</div>;
  }

  return (
    <div className="container page-section">
      <Link to="/admin/dashboard" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', color: '#94a3b8', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
        <ArrowLeft size={16} /> Back to Admin Dashboard
      </Link>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 style={{ fontSize: '1.65rem', color: '#24374a', marginBottom: '0.25rem' }}>Manage Space Managers</h1>
          <p style={{ color: '#596775' }}>Create representative accounts and assign them to manage digital notice boards.</p>
        </div>

        <button onClick={() => setShowCreateModal(true)} className="btn btn-primary">
          <UserPlus size={18} /> Provision New Manager
        </button>
      </div>

      {/* Generated Credentials Alert Banner if newly created */}
      {createdCredential && (
        <div style={{
          background: '#f0fdf4',
          border: '1px solid #bbf7d0',
          borderRadius: '5px',
          padding: '1.5rem',
          marginBottom: '2rem',
          boxShadow: 'none'
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.75rem' }}>
            <h3 style={{ color: '#15803d', display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '1.1rem' }}>
              <CheckCircle2 size={20} /> Manager Credentials Generated
            </h3>
            <button onClick={copyCredentials} className="btn btn-secondary btn-sm">
              {copied ? <Check size={14} color="#16a34a" /> : <Copy size={14} />}
              {copied ? 'Copied to Clipboard!' : 'Copy Credentials'}
            </button>
          </div>

          <div style={{ background: '#ffffff', padding: '1rem', borderRadius: '8px', border: '1px solid #dcfce7', fontFamily: 'monospace', fontSize: '0.95rem' }}>
            <p style={{ color: '#334155' }}>Username: <strong style={{ color: '#0284c7' }}>{createdCredential.user.username}</strong></p>
            <p style={{ color: '#334155' }}>Temporary Password: <strong style={{ color: '#d97706' }}>{createdCredential.temporary_password}</strong></p>
          </div>
          <p style={{ fontSize: '0.8rem', color: '#596775', marginTop: '0.5rem' }}>
            * Provide these credentials to the representative. The password is safely hashed in the database.
          </p>
        </div>
      )}

      {/* Managers List Table */}
      <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.9rem' }}>
            <thead>
              <tr style={{ background: '#f4f5f6', borderBottom: '1px solid #d6dce1', color: '#596775' }}>
                <th style={{ padding: '1rem' }}>Manager Username</th>
                <th style={{ padding: '1rem' }}>Assigned Space</th>
                <th style={{ padding: '1rem' }}>Account Status</th>
                <th style={{ padding: '1rem', textAlign: 'right' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {managers.map((m) => (
                <tr key={m.id} style={{ borderBottom: '1px solid #f1f5f9', opacity: m.is_active ? 1 : 0.6 }}>
                  <td style={{ padding: '1rem', color: '#24374a', fontWeight: 600 }}>
                    {m.username}
                  </td>
                  <td style={{ padding: '1rem' }}>
                    {m.space ? (
                      <span className="badge badge-space">{m.space.name}</span>
                    ) : (
                      <span style={{ color: '#596775', fontStyle: 'italic' }}>Unassigned</span>
                    )}
                  </td>
                  <td style={{ padding: '1rem' }}>
                    {m.is_active ? (
                      <span style={{ color: '#16a34a', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                        <CheckCircle2 size={14} /> Active
                      </span>
                    ) : (
                      <span style={{ color: '#dc2626', fontWeight: 600, display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                        <XCircle size={14} /> Disabled
                      </span>
                    )}
                  </td>
                  <td style={{ padding: '1rem', textAlign: 'right' }}>
                    <button
                      onClick={() => handleToggleActive(m)}
                      className="btn btn-sm btn-secondary"
                    >
                      {m.is_active ? 'Disable Manager' : 'Enable Manager'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Create Manager Modal */}
      {showCreateModal && (
        <div className="modal-overlay">
          <div className="modal-content">
            <h2 style={{ fontSize: '1.5rem', color: '#24374a', marginBottom: '1rem' }}>Provision Manager Account</h2>

            {error && (
              <div style={{ background: 'rgba(239, 68, 68, 0.12)', color: '#ef4444', padding: '0.75rem', borderRadius: '8px', marginBottom: '1rem', fontSize: '0.85rem' }}>
                {error}
              </div>
            )}

            <form onSubmit={handleCreateManager}>
              <div className="form-group">
                <label className="form-label">Username *</label>
                <input
                  type="text"
                  className="input-field"
                  placeholder="e.g. cse_xyz_482"
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label className="form-label">Temporary Password (Leave blank for auto-generate)</label>
                <input
                  type="text"
                  className="input-field"
                  placeholder="Auto-generated e.g. X7mK92pQ"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>

              <div className="form-group">
                <label className="form-label">Assign to Space *</label>
                <select
                  className="input-field"
                  value={selectedSpaceId}
                  onChange={(e) => setSelectedSpaceId(e.target.value)}
                  required
                >
                  <option value="">Select Space...</option>
                  {spaces.map((s) => (
                    <option key={s.id} value={s.id}>{s.name} ({s.type})</option>
                  ))}
                </select>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '1.5rem' }}>
                <button type="button" onClick={() => setShowCreateModal(false)} className="btn btn-secondary">
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary" disabled={submitting}>
                  {submitting ? 'Generating...' : 'Generate Credentials'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
