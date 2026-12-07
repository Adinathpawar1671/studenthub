import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../../api/client';
import { ArrowLeft, Trash2, Eye, EyeOff, AlertCircle, Edit } from 'lucide-react';
import { format } from 'date-fns';

export const AllNotices = () => {
  const [notices, setNotices] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchAllNotices = async () => {
    try {
      const res = await api.get('/admin/notices');
      setNotices(res.data);
    } catch (err) {
      console.error('Failed to load admin notices:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAllNotices();
  }, []);

  const handleDelete = async (noticeId) => {
    if (window.confirm('Super Admin Action: Delete this notice permanently?')) {
      try {
        await api.delete(`/admin/notices/${noticeId}`);
        fetchAllNotices();
      } catch (err) {
        alert(err.response?.data?.detail || 'Failed to delete notice.');
      }
    }
  };

  const handleToggleHide = async (notice) => {
    try {
      await api.put(`/admin/notices/${notice.id}`, { is_hidden: !notice.is_hidden });
      fetchAllNotices();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to update visibility.');
    }
  };

  const handleToggleImportant = async (notice) => {
    try {
      await api.put(`/admin/notices/${notice.id}`, { is_important: !notice.is_important });
      fetchAllNotices();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to update important status.');
    }
  };

  if (loading) {
    return <div className="container page-section empty-state">Loading Platform Notices...</div>;
  }

  return (
    <div className="container page-section">
      <Link to="/admin/dashboard" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', color: '#94a3b8', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
        <ArrowLeft size={16} /> Back to Admin Dashboard
      </Link>

      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '1.65rem', color: '#24374a', marginBottom: '0.25rem' }}>All notices</h1>
        <p style={{ color: '#596775' }}>Oversee, moderate, edit, or delete any notice across all Spaces on StudentHub.</p>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        {notices.map((n) => (
          <div
            key={n.id}
            className={`card ${n.is_important ? 'card-important' : ''}`}
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              flexWrap: 'wrap',
              gap: '1rem',
              opacity: n.is_hidden ? 0.6 : 1
            }}
          >
            <div style={{ flex: 1, minWidth: '280px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.4rem' }}>
                <span className="badge badge-space">{n.space_name}</span>
                <span className="badge badge-category">{n.category.replace('_', ' ')}</span>
                {n.is_important && <span className="badge badge-important">🔴 IMPORTANT</span>}
                {n.is_expired && <span className="badge badge-expired">EXPIRED</span>}
                {n.is_hidden && <span className="badge" style={{ background: '#f1f5f9', color: '#596775' }}>HIDDEN</span>}
              </div>

              <h3 style={{ fontSize: '1.1rem', color: '#24374a', marginBottom: '0.3rem' }}>{n.title}</h3>

              <div style={{ display: 'flex', gap: '1rem', fontSize: '0.78rem', color: '#596775' }}>
                <span>Posted: {format(new Date(n.created_at), 'MMM d, yyyy')}</span>
                {n.expires_at && (
                  <span style={{ color: n.is_expired ? '#dc2626' : '#d97706' }}>
                    Expires: {format(new Date(n.expires_at), 'MMM d, yyyy')}
                  </span>
                )}
              </div>
            </div>

            {/* Admin Override Action Bar */}
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
              <button
                onClick={() => handleToggleImportant(n)}
                className="btn btn-sm btn-secondary"
              >
                <AlertCircle size={15} color={n.is_important ? '#ef4444' : '#94a3b8'} />
                {n.is_important ? 'Unmark' : 'Important'}
              </button>

              <button
                onClick={() => handleToggleHide(n)}
                className="btn btn-sm btn-secondary"
              >
                {n.is_hidden ? <Eye size={15} /> : <EyeOff size={15} />}
                {n.is_hidden ? 'Unhide' : 'Hide'}
              </button>

              <button
                onClick={() => handleDelete(n.id)}
                className="btn btn-sm btn-danger"
                title="Super Admin Veto Delete"
              >
                <Trash2 size={15} /> Delete
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
