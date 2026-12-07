import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../../api/client';
import { Shield, LayoutGrid, Users, FileText, Plus, ArrowRight, AlertCircle, Trash2, Eye, EyeOff } from 'lucide-react';
import { format } from 'date-fns';

export const AdminDashboard = () => {
  const [stats, setStats] = useState(null);
  const [recentNotices, setRecentNotices] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchDashboardData = async () => {
    try {
      const [statsRes, noticesRes] = await Promise.all([
        api.get('/admin/stats'),
        api.get('/admin/notices')
      ]);
      setStats(statsRes.data);
      setRecentNotices(noticesRes.data.slice(0, 5));
    } catch (err) {
      console.error('Failed to load admin dashboard data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const handleDelete = async (noticeId) => {
    if (window.confirm('Super Admin Action: Delete this notice permanently?')) {
      try {
        await api.delete(`/admin/notices/${noticeId}`);
        fetchDashboardData();
      } catch (err) {
        alert(err.response?.data?.detail || 'Failed to delete notice.');
      }
    }
  };

  const handleToggleHide = async (notice) => {
    try {
      await api.put(`/admin/notices/${notice.id}`, { is_hidden: !notice.is_hidden });
      fetchDashboardData();
    } catch (err) {
      alert(err.response?.data?.detail || 'Failed to update notice visibility.');
    }
  };

  if (loading) {
    return <div className="container page-section empty-state">Loading Admin Dashboard...</div>;
  }

  return (
    <div className="container page-section">
      {/* Header Banner */}
      <div style={{
        background: '#ffffff',
        border: '1px solid #d6dce1',
        borderRadius: '5px',
        padding: '2rem',
        marginBottom: '2.5rem',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        flexWrap: 'wrap',
        gap: '1.5rem',
        boxShadow: 'none'
      }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '0.5rem' }}>
            <Shield size={22} color="#4f46e5" />
            <span style={{ color: '#4f46e5', fontWeight: 600, fontSize: '0.85rem', letterSpacing: '0.05em' }}>STUDENTHUB CENTRAL ADMINISTRATION</span>
          </div>
          <h1 style={{ fontSize: '1.65rem', color: '#24374a', marginBottom: '0.4rem' }}>
            Administration overview
          </h1>
          <p style={{ color: '#596775' }}>
            Manage campus notice boards (Spaces), provision Manager credentials, and publish/moderate platform content.
          </p>
        </div>

        <Link to="/manager/notices/new" className="btn btn-primary" style={{ padding: '0.8rem 1.5rem', display: 'inline-flex', alignItems: 'center', gap: '0.5rem' }}>
          <Plus size={20} /> Create Notice
        </Link>
      </div>

      <Link className="btn btn-primary" to="/admin/space-requests">Review space requests</Link>
      {/* Stats Grid */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(240px, 1fr))',
        gap: '1.5rem',
        marginBottom: '3rem'
      }}>
        <div className="card" style={{ borderLeft: '4px solid #4f46e5' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ fontSize: '0.85rem', color: '#596775', marginBottom: '0.25rem' }}>Platform Spaces</p>
              <h3 style={{ fontSize: '1.65rem', color: '#24374a' }}>{stats?.spaces?.total || 0}</h3>
              <p style={{ fontSize: '0.75rem', color: '#16a34a', fontWeight: 500 }}>{stats?.spaces?.active || 0} Active Spaces</p>
            </div>
            <LayoutGrid size={32} color="#4f46e5" opacity={0.7} />
          </div>
        </div>

        <div className="card" style={{ borderLeft: '4px solid #0284c7' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ fontSize: '0.85rem', color: '#596775', marginBottom: '0.25rem' }}>Space Managers</p>
              <h3 style={{ fontSize: '1.65rem', color: '#24374a' }}>{stats?.managers?.total || 0}</h3>
              <p style={{ fontSize: '0.75rem', color: '#0284c7', fontWeight: 500 }}>{stats?.managers?.active || 0} Active Managers</p>
            </div>
            <Users size={32} color="#0284c7" opacity={0.7} />
          </div>
        </div>

        <div className="card" style={{ borderLeft: '4px solid #d946ef' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
            <div>
              <p style={{ fontSize: '0.85rem', color: '#596775', marginBottom: '0.25rem' }}>Total Notices</p>
              <h3 style={{ fontSize: '1.65rem', color: '#24374a' }}>{stats?.notices?.total || 0}</h3>
              <p style={{ fontSize: '0.75rem', color: '#596775' }}>Platform Wide</p>
            </div>
            <FileText size={32} color="#d946ef" opacity={0.7} />
          </div>
        </div>
      </div>

      {/* Recent Notices Feed on Admin Dashboard */}
      <div style={{ marginBottom: '3rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
          <h2 style={{ fontSize: '1.4rem', color: '#24374a' }}>Recent Platform Notices</h2>
          <Link to="/admin/notices" style={{ fontSize: '0.9rem', color: '#4f46e5', display: 'flex', alignItems: 'center', gap: '0.3rem', fontWeight: 600 }}>
            View all {stats?.notices?.total || 0} notices <ArrowRight size={16} />
          </Link>
        </div>

        {recentNotices.length === 0 ? (
          <div className="empty-state">No notices posted yet.</div>
        ) : (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.85rem' }}>
            {recentNotices.map((n) => (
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
                  opacity: n.is_hidden ? 0.6 : 1
                }}
              >
                <div style={{ flex: 1, minWidth: '260px' }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', marginBottom: '0.3rem' }}>
                    <span className="badge badge-space">{n.space_name}</span>
                    <span className="badge badge-category">{n.category.replace('_', ' ')}</span>
                    {n.is_important && <span className="badge badge-important">🔴 IMPORTANT</span>}
                    {n.is_expired && <span className="badge badge-expired">EXPIRED</span>}
                    {n.is_hidden && <span className="badge" style={{ background: '#f1f5f9', color: '#596775' }}>HIDDEN</span>}
                  </div>

                  <h3 style={{ fontSize: '1.05rem', color: '#24374a', marginBottom: '0.2rem' }}>{n.title}</h3>

                  <div style={{ display: 'flex', gap: '1rem', fontSize: '0.75rem', color: '#596775' }}>
                    <span>Posted: {format(new Date(n.created_at), 'MMM d, yyyy')}</span>
                    {n.expires_at && (
                      <span style={{ color: n.is_expired ? '#dc2626' : '#d97706' }}>
                        Expires: {format(new Date(n.expires_at), 'MMM d, yyyy')}
                      </span>
                    )}
                  </div>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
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
                    title="Delete notice"
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Admin Modules Navigation */}
      <h2 style={{ fontSize: '1.4rem', color: '#24374a', marginBottom: '1.5rem' }}>Administration Modules</h2>

      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
        gap: '1.5rem'
      }}>
        {/* Module 1: Manage Spaces */}
        <Link to="/admin/spaces" className="card card-hover" style={{ textDecoration: 'none' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
            <div style={{ background: '#eef2ff', padding: '0.75rem', borderRadius: '5px' }}>
              <LayoutGrid size={24} color="#4f46e5" />
            </div>
            <div>
              <h3 style={{ fontSize: '1.15rem', color: '#24374a' }}>Manage Spaces</h3>
              <p style={{ fontSize: '0.8rem', color: '#4f46e5', fontWeight: 600 }}>Create & Disable Spaces</p>
            </div>
          </div>
          <p style={{ fontSize: '0.875rem', color: '#596775', lineHeight: '1.5', marginBottom: '1.25rem' }}>
            Add new department or community notice boards, edit space configurations, and enable/disable public visibility.
          </p>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: '#4f46e5', fontWeight: 600, fontSize: '0.9rem' }}>
            Open Spaces Portal <ArrowRight size={16} />
          </div>
        </Link>

        {/* Module 2: Manage Managers */}
        <Link to="/admin/managers" className="card card-hover" style={{ textDecoration: 'none' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
            <div style={{ background: '#f0f9ff', padding: '0.75rem', borderRadius: '5px' }}>
              <Users size={24} color="#0284c7" />
            </div>
            <div>
              <h3 style={{ fontSize: '1.15rem', color: '#24374a' }}>Manage Managers</h3>
              <p style={{ fontSize: '0.8rem', color: '#0284c7', fontWeight: 600 }}>Provision Accounts & Credentials</p>
            </div>
          </div>
          <p style={{ fontSize: '0.875rem', color: '#596775', lineHeight: '1.5', marginBottom: '1.25rem' }}>
            Create Space Manager accounts, generate temporary login credentials, assign managers to spaces, or revoke access.
          </p>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: '#0284c7', fontWeight: 600, fontSize: '0.9rem' }}>
            Open Manager Accounts Portal <ArrowRight size={16} />
          </div>
        </Link>

        {/* Module 3: All Notices */}
        <Link to="/admin/notices" className="card card-hover" style={{ textDecoration: 'none' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '1rem' }}>
            <div style={{ background: '#fdf2f8', padding: '0.75rem', borderRadius: '5px' }}>
              <FileText size={24} color="#d946ef" />
            </div>
            <div>
              <h3 style={{ fontSize: '1.15rem', color: '#24374a' }}>All Notices (Veto Control)</h3>
              <p style={{ fontSize: '0.8rem', color: '#d946ef', fontWeight: 600 }}>Platform Moderation</p>
            </div>
          </div>
          <p style={{ fontSize: '0.875rem', color: '#596775', lineHeight: '1.5', marginBottom: '1.25rem' }}>
            Inspect all notices across all spaces. Exercise administrative veto power to hide, edit, or delete any notice platform-wide.
          </p>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: '#d946ef', fontWeight: 600, fontSize: '0.9rem' }}>
            Open All Notices Portal <ArrowRight size={16} />
          </div>
        </Link>
      </div>
    </div>
  );
};
