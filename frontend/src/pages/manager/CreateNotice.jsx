import React, { useState, useEffect } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import api from '../../api/client';
import { useAuth } from '../../context/AuthContext';
import { ArrowLeft, Upload, Paperclip, AlertCircle } from 'lucide-react';

export const CreateNotice = () => {
  const { user } = useAuth();
  const isAdmin = user?.role === 'SUPER_ADMIN';

  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [category, setCategory] = useState('GENERAL');
  const [isImportant, setIsImportant] = useState(false);
  const [expiresAt, setExpiresAt] = useState('');
  const [attachmentUrl, setAttachmentUrl] = useState('');
  const [spaces, setSpaces] = useState([]);
  const [selectedSpaceId, setSelectedSpaceId] = useState('');

  const [uploading, setUploading] = useState(false);
  const [uploadSuccess, setUploadSuccess] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const navigate = useNavigate();

  useEffect(() => {
    if (isAdmin) {
      api.get('/spaces')
        .then((res) => {
          setSpaces(res.data);
          if (res.data.length > 0) {
            setSelectedSpaceId(res.data[0].id.toString());
          }
        })
        .catch((err) => console.error('Failed to load spaces for admin notice creation:', err));
    }
  }, [isAdmin]);

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setUploading(true);
    setError('');
    setUploadSuccess('');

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
    if (!title.trim() || !description.trim()) {
      setError('Please fill in both title and description.');
      return;
    }

    setLoading(true);
    setError('');

    try {
      await api.post('/manager/notices', {
        title,
        description,
        category,
        is_important: isImportant,
        expires_at: expiresAt ? new Date(expiresAt).toISOString() : null,
        attachment_url: attachmentUrl || null,
        space_id: isAdmin && selectedSpaceId ? parseInt(selectedSpaceId) : null
      });

      if (isAdmin) {
        navigate('/admin/dashboard');
      } else {
        navigate('/manager/dashboard');
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to create notice.');
    } finally {
      setLoading(false);
    }
  };

  const backUrl = isAdmin ? '/admin/dashboard' : '/manager/dashboard';

  return (
    <div className="container page-section" style={{ maxWidth: '750px' }}>
      <Link to={backUrl} style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', color: '#596775', marginBottom: '1.25rem', fontSize: '0.88rem' }}>
        <ArrowLeft size={15} /> Back to {isAdmin ? 'Admin Dashboard' : 'Manager Dashboard'}
      </Link>

      <div className="card" style={{ padding: '2.25rem' }}>
        <h1 style={{ fontSize: '1.65rem', color: '#24374a', marginBottom: '1.5rem', fontWeight: 650 }}>
          {isAdmin ? 'Publish Notice (Super Admin)' : 'Publish New Notice'}
        </h1>

        {error && (
          <div style={{
            background: '#fef2f2',
            border: '1px solid #fecaca',
            color: '#dc2626',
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
          {/* Target Space for Super Admin */}
          {isAdmin && (
            <div className="form-group" style={{ background: '#f4f5f6', padding: '1rem', borderRadius: '8px', border: '1px solid #d6dce1' }}>
              <label className="form-label" style={{ color: '#24374a' }}>Target Space (Digital Notice Board) *</label>
              <select
                className="input-field"
                value={selectedSpaceId}
                onChange={(e) => setSelectedSpaceId(e.target.value)}
                required
              >
                {spaces.map((s) => (
                  <option key={s.id} value={s.id}>
                    {s.name} ({s.type.replace('_', ' ')})
                  </option>
                ))}
              </select>
              <p style={{ fontSize: '0.78rem', color: '#596775', marginTop: '0.35rem' }}>
                As Super Admin, you can publish notices to any Space on StudentHub.
              </p>
            </div>
          )}

          {/* Title */}
          <div className="form-group">
            <label className="form-label">Notice Title *</label>
            <input
              type="text"
              className="input-field"
              placeholder="e.g. DBMS Internal Examination Timetable Released"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              required
            />
          </div>

          {/* Description */}
          <div className="form-group">
            <label className="form-label">Notice Description *</label>
            <textarea
              className="input-field"
              placeholder="Provide clear details regarding schedule, venue, instructions, or deadlines..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              rows={6}
              required
            />
          </div>

          {/* Category & Expiry Date Row */}
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem' }}>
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
              <label className="form-label">Expiry Date (Optional)</label>
              <input
                type="date"
                className="input-field"
                value={expiresAt}
                onChange={(e) => setExpiresAt(e.target.value)}
              />
            </div>
          </div>

          {/* Important Checkbox */}
          <div className="form-group" style={{ margin: '0.85rem 0' }}>
            <label className="checkbox-group">
              <input
                type="checkbox"
                checked={isImportant}
                onChange={(e) => setIsImportant(e.target.checked)}
                style={{ width: '17px', height: '17px', accentColor: '#dc2626' }}
              />
              <span style={{ fontWeight: 600, color: isImportant ? '#dc2626' : '#334155', fontSize: '0.9rem' }}>
                Mark as Important Notice (Pins to top with visual indicator)
              </span>
            </label>
          </div>

          {/* Attachment Upload */}
          <div className="form-group" style={{ background: '#f4f5f6', padding: '1rem', borderRadius: '8px', border: '1px solid #d6dce1', marginTop: '1.25rem' }}>
            <label className="form-label" style={{ marginBottom: '0.4rem' }}>Notice Attachment (PDF, JPG, PNG)</label>
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', flexWrap: 'wrap' }}>
              <label className="btn btn-secondary btn-sm" style={{ cursor: 'pointer' }}>
                <Upload size={15} /> Choose File
                <input
                  type="file"
                  accept=".pdf,.jpg,.jpeg,.png"
                  onChange={handleFileUpload}
                  style={{ display: 'none' }}
                />
              </label>
              {uploading && <span style={{ fontSize: '0.82rem', color: '#315b7d' }}>Uploading...</span>}
              {uploadSuccess && <span style={{ fontSize: '0.82rem', color: '#16a34a' }}>{uploadSuccess}</span>}
            </div>

            {attachmentUrl && (
              <div style={{ marginTop: '0.65rem', fontSize: '0.8rem', color: '#596775', display: 'flex', alignItems: 'center', gap: '0.4rem' }}>
                <Paperclip size={13} color="#315b7d" />
                <span>Uploaded: {attachmentUrl}</span>
              </div>
            )}
          </div>

          {/* Action Buttons */}
          <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '1.75rem' }}>
            <Link to={backUrl} className="btn btn-secondary">
              Cancel
            </Link>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Publishing...' : 'Publish Notice'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};
