import React, { useEffect, useState } from 'react';
import { useParams, Link, useNavigate } from 'react-router-dom';
import api from '../api/client';
import { ArrowLeft, Calendar, Clock, Paperclip, AlertCircle, Download, Building2 } from 'lucide-react';
import { format } from 'date-fns';

export const NoticeDetail = () => {
  const { noticeId } = useParams();
  const [notice, setNotice] = useState(null);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    const fetchNotice = async () => {
      try {
        const res = await api.get(`/notices/${noticeId}`);
        setNotice(res.data);
      } catch (err) {
        console.error('Failed to load notice:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchNotice();
  }, [noticeId]);

  if (loading) {
    return <div className="container page-section empty-state">Loading Notice...</div>;
  }

  if (!notice) {
    return (
      <div className="container page-section empty-state">
        <h2 style={{ color: '#24374a' }}>Notice Not Found</h2>
        <p>The notice you are looking for may have been deleted or hidden.</p>
        <button onClick={() => navigate(-1)} className="btn btn-primary" style={{ marginTop: '1rem' }}>
          Go Back
        </button>
      </div>
    );
  }

  const formatDate = (dateStr) => {
    if (!dateStr) return null;
    try {
      return format(new Date(dateStr), 'MMMM d, yyyy');
    } catch (e) {
      return dateStr;
    }
  };

  return (
    <div className="container page-section" style={{ maxWidth: '820px' }}>
      {/* Back Button */}
      <button
        onClick={() => navigate(-1)}
        style={{
          background: 'none',
          border: 'none',
          color: '#596775',
          display: 'inline-flex',
          alignItems: 'center',
          gap: '0.4rem',
          cursor: 'pointer',
          marginBottom: '1.25rem',
          fontSize: '0.88rem'
        }}
      >
        <ArrowLeft size={15} /> Back to Notices
      </button>

      {/* Main Notice Box */}
      <div className={`card ${notice.is_important ? 'card-important' : ''}`} style={{ padding: '2.5rem' }}>
        {/* Header Badges */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem', marginBottom: '1.25rem', alignItems: 'center' }}>
          {notice.is_important && (
            <span className="badge badge-important">
              <AlertCircle size={13} /> IMPORTANT
            </span>
          )}

          <span className="badge badge-category">
            {notice.category.replace('_', ' ')}
          </span>

          <Link to={`/spaces/${notice.space_id}`} style={{ textDecoration: 'none' }}>
            <span className="badge badge-space">
              <Building2 size={12} /> {notice.space_name}
            </span>
          </Link>

          {notice.is_expired && (
            <span className="badge badge-expired">EXPIRED</span>
          )}
        </div>

        {/* Title */}
        <h1 style={{ fontSize: '1.65rem', color: '#24374a', marginBottom: '0.85rem', lineHeight: '1.3' }}>
          {notice.title}
        </h1>

        {/* Meta Bar */}
        <div style={{
          display: 'flex',
          flexWrap: 'wrap',
          gap: '1.5rem',
          paddingBottom: '1.25rem',
          marginBottom: '1.5rem',
          borderBottom: '1px solid #f1f5f9',
          fontSize: '0.85rem',
          color: '#596775'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
            <Calendar size={15} color="#94a3b8" />
            <span>Posted: {formatDate(notice.created_at)}</span>
          </div>

          {notice.expires_at && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', color: notice.is_expired ? '#dc2626' : '#d97706', fontWeight: 500 }}>
              <Clock size={15} />
              <span>Expires: {formatDate(notice.expires_at)}</span>
            </div>
          )}
        </div>

        {/* Notice Content / Description */}
        <div style={{
          color: '#334155',
          fontSize: '1rem',
          lineHeight: '1.8',
          whiteSpace: 'pre-line',
          marginBottom: '2rem'
        }}>
          {notice.description}
        </div>

        {/* Attachment Card */}
        {notice.attachment_url && (
          <div style={{
            background: '#f4f5f6',
            border: '1px solid #d6dce1',
            borderRadius: '5px',
            padding: '1.25rem',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '1rem'
          }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <div style={{ background: '#ffffff', border: '1px solid #d6dce1', padding: '0.6rem', borderRadius: '8px' }}>
                <Paperclip size={20} color="#315b7d" />
              </div>
              <div>
                <h4 style={{ fontSize: '0.92rem', color: '#24374a' }}>Notice Attachment</h4>
                <p style={{ fontSize: '0.78rem', color: '#596775' }}>PDF / Image Document</p>
              </div>
            </div>

            <a
              href={notice.attachment_url}
              target="_blank"
              rel="noopener noreferrer"
              className="btn btn-secondary btn-sm"
              style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem' }}
            >
              <Download size={14} /> Download Attachment
            </a>
          </div>
        )}
      </div>
    </div>
  );
};
