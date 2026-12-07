import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../../api/client';
import { ArrowLeft, Plus, Building2, CheckCircle2, XCircle, Edit } from 'lucide-react';

export const ManageSpaces = () => {
  const [spaces, setSpaces] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);

  // New Space Form State
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [college, setCollege] = useState('Main Campus University');
  const [type, setType] = useState('DEPARTMENT');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const fetchSpaces = async () => {
    try {
      const res = await api.get('/admin/spaces');
      setSpaces(res.data);
    } catch (err) {
      console.error('Failed to load admin spaces:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSpaces();
  }, []);

  const handleCreateSpace = async (e) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);

    try {
      await api.post('/admin/spaces', {
        name,
        description,
        college,
        type
      });

      setShowCreateModal(false);
      setName('');
      setDescription('');
      fetchSpaces();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create Space.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleToggleActive = async (space) => {
    try {
      await api.put(`/admin/spaces/${space.id}`, {
        is_active: !space.is_active
      });
      fetchSpaces();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to update Space status.');
    }
  };

  if (loading) {
    return <div className="container page-section empty-state">Loading Spaces...</div>;
  }

  return (
    <div className="container page-section">
      <Link to="/admin/dashboard" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', color: '#94a3b8', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
        <ArrowLeft size={16} /> Back to Admin Dashboard
      </Link>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div>
          <h1 style={{ fontSize: '1.65rem', color: '#24374a', marginBottom: '0.25rem' }}>Manage Spaces</h1>
          <p style={{ color: '#596775' }}>Create and configure digital notice boards for campus departments and functions.</p>
        </div>

        <button onClick={() => setShowCreateModal(true)} className="btn btn-primary">
          <Plus size={18} /> Create New Space
        </button>
      </div>

      {/* Spaces Table / List */}
      <div className="card" style={{ padding: 0, overflow: 'hidden' }}>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left', fontSize: '0.9rem' }}>
            <thead>
              <tr style={{ background: '#f4f5f6', borderBottom: '1px solid #d6dce1', color: '#596775' }}>
                <th style={{ padding: '1rem' }}>Space Name</th>
                <th style={{ padding: '1rem' }}>Type</th>
                <th style={{ padding: '1rem' }}>College</th>
                <th style={{ padding: '1rem' }}>Status</th>
                <th style={{ padding: '1rem', textAlign: 'right' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {spaces.map((s) => (
                <tr key={s.id} style={{ borderBottom: '1px solid #f1f5f9', opacity: s.is_active ? 1 : 0.6 }}>
                  <td style={{ padding: '1rem', color: '#24374a', fontWeight: 600 }}>
                    {s.name}
                    <p style={{ fontSize: '0.8rem', color: '#596775', fontWeight: 400 }}>{s.description}</p>
                  </td>
                  <td style={{ padding: '1rem' }}>
                    <span className="badge badge-category">{s.type.replace('_', ' ')}</span>
                  </td>
                  <td style={{ padding: '1rem', color: '#596775' }}>{s.college}</td>
                  <td style={{ padding: '1rem' }}>
                    {s.is_active ? (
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
                      onClick={() => handleToggleActive(s)}
                      className="btn btn-sm btn-secondary"
                    >
                      {s.is_active ? 'Disable' : 'Enable'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Create Space Modal */}
      {showCreateModal && (
        <div className="modal-overlay">
          <div className="modal-content">
            <h2 style={{ fontSize: '1.5rem', color: '#24374a', marginBottom: '1rem' }}>Create New Space</h2>

            {error && (
              <div style={{ background: 'rgba(239, 68, 68, 0.12)', color: '#ef4444', padding: '0.75rem', borderRadius: '8px', marginBottom: '1rem', fontSize: '0.85rem' }}>
                {error}
              </div>
            )}

            <form onSubmit={handleCreateSpace}>
              <div className="form-group">
                <label className="form-label">Space Name *</label>
                <input
                  type="text"
                  className="input-field"
                  placeholder="e.g. Civil Engineering Department"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label className="form-label">Description *</label>
                <textarea
                  className="input-field"
                  placeholder="Purpose and notice guidelines for this Space..."
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  rows={3}
                  required
                />
              </div>

              <div className="form-group">
                <label className="form-label">College / Campus</label>
                <input
                  type="text"
                  className="input-field"
                  value={college}
                  onChange={(e) => setCollege(e.target.value)}
                  required
                />
              </div>

              <div className="form-group">
                <label className="form-label">Space Category Type *</label>
                <select
                  className="input-field"
                  value={type}
                  onChange={(e) => setType(e.target.value)}
                >
                  <option value="DEPARTMENT">Department</option>
                  <option value="COLLEGE">College Notices</option>
                  <option value="STUDENT_COMMUNITY">Student Community</option>
                  <option value="ACADEMIC">Academic</option>
                  <option value="ACCOMMODATION">Accommodation</option>
                  <option value="LOST_AND_FOUND">Lost & Found</option>
                  <option value="OPPORTUNITIES">Opportunities</option>
                  <option value="EVENTS">Events</option>
                  <option value="GENERAL">General</option>
                </select>
              </div>

              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '1.5rem' }}>
                <button type="button" onClick={() => setShowCreateModal(false)} className="btn btn-secondary">
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary" disabled={submitting}>
                  {submitting ? 'Creating...' : 'Create Space'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
