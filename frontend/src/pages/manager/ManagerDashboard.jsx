import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import { Plus, Edit, Trash2, Eye, EyeOff, AlertCircle } from 'lucide-react';
import { format } from 'date-fns';

export const ManagerDashboard = () => {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [notices, setNotices] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchDashboard = async () => {
    try {
      const [meRes, noticesRes] = await Promise.all([
        api.get('/manager/me'),
        api.get('/manager/notices')
      ]);
      setData(meRes.data);
      setNotices(noticesRes.data);
    } catch (err) {
      console.error('Failed to load manager dashboard:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboard();
  }, []);

  const handleDelete = async (noticeId) => {
    if (window.confirm('Are you sure you want to delete this notice?')) {
      try {
        await api.delete(`/manager/notices/${noticeId}`);
        fetchDashboard();
      } catch (err) {
        alert(err.response?.data?.detail || 'Failed to delete notice');
      }
    }
  };

  const handleToggleHide = async (notice) => {
    try {
      await api.put(`/manager/notices/${notice.id}`, { is_hidden: !notice.is_hidden });
      fetchDashboard();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to update notice visibility');
    }
  };

  const handleToggleImportant = async (notice) => {
    try {
      await api.put(`/manager/notices/${notice.id}`, { is_important: !notice.is_important });
      fetchDashboard();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to update notice important flag');
    }
  };

  if (loading) {
    return <div className="container page-section empty-state">Loading Manager Dashboard...</div>;
  }

  const space = data?.space;
  const stats = data?.stats;

  return (
    <div className="container page-section">
      {/* Header Banner */}
      <div style={{
        background: '#ffffff',
        border: '1px solid #d6dce1',
        borderRadius: '5px',
        padding: '1.75rem',
        marginBottom: '1.75rem',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        flexWrap: 'wrap',
        gap: '1rem',
        boxShadow: 'none'
      }}>
        <div>
          <span className="badge badge-space" style={{ marginBottom: '0.4rem' }}>
            {space ? space.type.replace('_', ' ') : 'MANAGEMENT PORTAL'}
          </span>
          <h1 style={{ fontSize: '1.65rem', color: '#24374a', marginBottom: '0.25rem', fontWeight: 650 }}>
            {space ? space.name : 'Space Dashboard'}
          </h1>
          <p style={{ color: '#596775', fontSize: '0.875rem' }}>
            Manager: <strong style={{ color: '#24374a' }}>{user?.username}</strong>
          </p>
        </div>

        <Link to="/manager/notices/new" className="btn btn-primary" style={{ padding: '0.65rem 1.25rem' }}>
          <Plus size={16} /> Create Notice
        </Link>
      </div>

      {/* Stats Cards */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
        gap: '1rem',
        marginBottom: '2rem'
      }}>
        <div className="card" style={{ borderLeft: '3px solid #24374a', padding: '1.25rem' }}>
          <p style={{ fontSize: '0.8rem', color: '#596775', marginBottom: '0.2rem' }}>Total Notices</p>
          <h3 style={{ fontSize: '1.65rem', color: '#24374a' }}>{stats?.total_notices || 0}</h3>
        </div>

        <div className="card" style={{ borderLeft: '3px solid #16a34a', padding: '1.25rem' }}>
          <p style={{ fontSize: '0.8rem', color: '#596775', marginBottom: '0.2rem' }}>Active Notices</p>
          <h3 style={{ fontSize: '1.65rem', color: '#16a34a' }}>{stats?.active_notices || 0}</h3>
        </div>

        <div className="card" style={{ borderLeft: '3px solid #d97706', padding: '1.25rem' }}>
          <p style={{ fontSize: '0.8rem', color: '#596775', marginBottom: '0.2rem' }}>Expired Notices</p>
          <h3 style={{ fontSize: '1.65rem', color: '#d97706' }}>{stats?.expired_notices || 0}</h3>
        </div>
      </div>

      {/* Notices Management List */}
      <div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
          <h2 style={{ fontSize: '1.25rem', color: '#24374a' }}>My notices</h2>
          <span style={{ fontSize: '0.825rem', color: '#596775' }}>Showing notices for {space?.name}</span>
        </div>

        {notices.length === 0 ? (
          <div className="empty-state">
            <h3 style={{ color: '#24374a' }}>No notices published yet</h3>
            <p>Click "Create Notice" to publish your first notice for this Space.</p>
          </div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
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
                  padding: '1.25rem',
                  opacity: n.is_hidden ? 0.65 : 1
                }}
              >
                <div style={{ flex: 1, minWidth: '260px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.35rem' }}>
                    {n.is_important && (
                      <span className="badge badge-important">IMPORTANT</span>
                    )}
                    <span className="badge badge-category">{n.category.replace('_', ' ')}</span>
                    {n.is_expired && <span className="badge badge-expired">EXPIRED</span>}
                    {n.is_hidden && <span className="badge" style={{ background: '#f1f5f9', color: '#596775', border: '1px solid #d6dce1' }}>HIDDEN</span>}
                  </div>

                  <h3 style={{ fontSize: '1.05rem', color: '#24374a', marginBottom: '0.25rem', fontWeight: 700 }}>{n.title}</h3>

                  <div style={{ display: 'flex', gap: '1rem', fontSize: '0.78rem', color: '#596775' }}>
                    <span>Posted: {format(new Date(n.created_at), 'MMM d, yyyy')}</span>
                    {n.expires_at && (
                      <span style={{ color: n.is_expired ? '#dc2626' : '#d97706', fontWeight: 500 }}>
                        Expires: {format(new Date(n.expires_at), 'MMM d, yyyy')}
                      </span>
                    )}
                  </div>
                </div>

                {/* Actions Toolbar */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                  <button
                    onClick={() => handleToggleImportant(n)}
                    className="btn btn-sm btn-secondary"
                    title="Toggle Important status"
                  >
                    <AlertCircle size={14} color={n.is_important ? '#dc2626' : '#596775'} />
                    {n.is_important ? 'Unmark' : 'Important'}
                  </button>

                  <button
                    onClick={() => handleToggleHide(n)}
                    className="btn btn-sm btn-secondary"
                    title="Toggle visibility"
                  >
                    {n.is_hidden ? <Eye size={14} /> : <EyeOff size={14} />}
                    {n.is_hidden ? 'Unhide' : 'Hide'}
                  </button>

                  <Link to={`/manager/notices/${n.id}/edit`} className="btn btn-sm btn-secondary">
                    <Edit size={14} /> Edit
                  </Link>

                  <button
                    onClick={() => handleDelete(n.id)}
                    className="btn btn-sm btn-danger"
                    title="Delete notice"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
