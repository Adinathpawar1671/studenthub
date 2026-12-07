import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import api from '../../api/client';
import { ArrowLeft, Upload, Paperclip, AlertCircle } from 'lucide-react';
import { format } from 'date-fns';

export const EditNotice = () => {
  const { noticeId } = useParams();
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [category, setCategory] = useState('GENERAL');
  const [isImportant, setIsImportant] = useState(false);
  const [expiresAt, setExpiresAt] = useState('');
  const [attachmentUrl, setAttachmentUrl] = useState('');
  const [uploading, setUploading] = useState(false);
  const [uploadSuccess, setUploadSuccess] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  const navigate = useNavigate();

  useEffect(() => {
    const fetchNotice = async () => {
      try {
        const res = await api.get(`/notices/${noticeId}`);
        const n = res.data;
        setTitle(n.title);
        setDescription(n.description);
        setCategory(n.category);
        setIsImportant(n.is_important);
        setAttachmentUrl(n.attachment_url || '');
        if (n.expires_at) {
          setExpiresAt(format(new Date(n.expires_at), 'yyyy-MM-dd'));
        }
      } catch (err) {
        setError('Failed to fetch notice details or permission denied.');
      } finally {
        setLoading(false);
      }
    };

    fetchNotice();
  }, [noticeId]);

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setUploading(true);
    setError('');

    try {
      const res = await api.post('/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      setAttachmentUrl(res.data.attachment_url);
      setUploadSuccess(`File '${res.data.filename}' uploaded successfully!`);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to upload attachment.');
    } finally {
      setUploading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    setError('');

    try {
      await api.put(`/manager/notices/${noticeId}`, {
        title,
        description,
        category,
        is_important: isImportant,
        expires_at: expiresAt ? new Date(expiresAt).toISOString() : null,
        attachment_url: attachmentUrl || null
      });

      navigate('/manager/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to save notice edits.');
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <div className="container page-section empty-state">Loading notice details...</div>;
  }

  return (
    <div className="container page-section" style={{ maxWidth: '750px' }}>
      <Link to="/manager/dashboard" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', color: '#94a3b8', marginBottom: '1.5rem', fontSize: '0.9rem' }}>
        <ArrowLeft size={16} /> Back to Dashboard
      </Link>

      <div className="card" style={{ padding: '2.5rem' }}>
        <h1 style={{ fontSize: '1.75rem', color: '#24374a', marginBottom: '1.5rem' }}>Edit Notice</h1>

        {error && (
          <div style={{
            background: 'rgba(239, 68, 68, 0.12)',
            border: '1px solid rgba(239, 68, 68, 0.3)',
            color: '#ef4444',
            padding: '0.75rem 1rem',
            borderRadius: '8px',
            fontSize: '0.85rem',
            marginBottom: '1.25rem',
            display: 'flex',
            alignItems: 'center',
            gap: '0.5rem'
          }}>
            <AlertCircle size={16} /> {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="form-label">Notice Title *</label>
            <input
              type="text"
              className="input-field"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label className="form-label">Notice Description *</label>
            <textarea
              className="input-field"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              rows={6}
              required
            />
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1.25rem' }}>
            <div className="form-group">
              <label className="form-label">Notice Category *</label>
              <select
                className="input-field"
                value={category}
                onChange={(e) => setCategory(e.target.value)}
              >
                <option value="GENERAL">General</option>
                <option value="ACADEMIC">Academic</option>
                <option value="EXAM">Exam</option>
                <option value="ASSIGNMENT">Assignment</option>
                <option value="EVENT">Event</option>
                <option value="OPPORTUNITY">Opportunity</option>
                <option value="STUDY_MATERIAL">Study Material</option>
                <option value="ACCOMMODATION">Accommodation</option>
                <option value="LOST_AND_FOUND">Lost & Found</option>
                <option value="BUY_SELL">Buy & Sell</option>
                <option value="OTHER">Other</option>
              </select>
            </div>

            <div className="form-group">
              <label className="form-label">Expiry Date</label>
              <input
                type="date"
                className="input-field"
                value={expiresAt}
                onChange={(e) => setExpiresAt(e.target.value)}
              />
            </div>
          </div>

          <div className="form-group" style={{ margin: '1rem 0' }}>
            <label className="checkbox-group">
              <input
                type="checkbox"
                checked={isImportant}
                onChange={(e) => setIsImportant(e.target.checked)}
                style={{ width: '18px', height: '18px', accentColor: '#dc2626' }}
              />
              <span style={{ fontWeight: 600, color: isImportant ? '#dc2626' : '#475569' }}>
                🔴 Mark as Important Notice
              </span>
            </label>
          </div>

          <div className="form-group" style={{ background: '#f4f5f6', padding: '1.25rem', borderRadius: '5px', border: '1px solid #d6dce1', marginTop: '1.5rem' }}>
            <label className="form-label" style={{ marginBottom: '0.5rem' }}>Attachment</label>
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
              <label className="btn btn-secondary btn-sm" style={{ cursor: 'pointer' }}>
                <Upload size={16} /> Replace Attachment
                <input
                  type="file"
                  accept=".pdf,.jpg,.jpeg,.png"
                  onChange={handleFileUpload}
                  style={{ display: 'none' }}
                />
              </label>
              {uploading && <span style={{ fontSize: '0.85rem', color: '#0284c7' }}>Uploading...</span>}
              {uploadSuccess && <span style={{ fontSize: '0.85rem', color: '#16a34a' }}>{uploadSuccess}</span>}
            </div>

            {attachmentUrl && (
              <div style={{ marginTop: '0.75rem', fontSize: '0.8rem', color: '#596775', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <Paperclip size={14} color="#0284c7" />
                <span>Current File: {attachmentUrl}</span>
              </div>
            )}
          </div>

          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '1rem', marginTop: '2rem' }}>
            <Link to="/manager/dashboard" className="btn btn-secondary">
              Cancel
            </Link>
            <button type="submit" className="btn btn-primary" disabled={saving}>
              {saving ? 'Saving...' : 'Save Changes'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
