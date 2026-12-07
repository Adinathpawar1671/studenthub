import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api/client';
import { 
  Users, Mail, MapPin, Search, ArrowRight, Copy, Check, 
  Building2, ExternalLink, Info, Sparkles 
} from 'lucide-react';

export const ManagersDirectory = () => {
  const [managers, setManagers] = useState([]);
  const [filteredManagers, setFilteredManagers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedType, setSelectedType] = useState('ALL');
  const [copiedId, setCopiedId] = useState(null);

  const filterTypes = [
    { label: 'All Spaces', value: 'ALL' },
    { label: 'Departments', value: 'DEPARTMENT' },
    { label: 'College Notices', value: 'COLLEGE' },
    { label: 'Academic & Resources', value: 'ACADEMIC' },
    { label: 'Accommodation', value: 'ACCOMMODATION' },
    { label: 'Opportunities & T&P', value: 'OPPORTUNITIES' },
    { label: 'Events & Clubs', value: 'EVENTS' },
    { label: 'Lost & Found', value: 'LOST_AND_FOUND' },
  ];

  useEffect(() => {
    const fetchDirectory = async () => {
      try {
        const res = await api.get('/managers/directory');
        setManagers(res.data);
        setFilteredManagers(res.data);
      } catch (err) {
        console.error('Failed to load space managers directory:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchDirectory();
  }, []);

  useEffect(() => {
    let result = managers;

    if (selectedType !== 'ALL') {
      result = result.filter(m => m.space_type === selectedType);
    }

    if (searchTerm.trim()) {
      const term = searchTerm.toLowerCase();
      result = result.filter(m => 
        m.space_name.toLowerCase().includes(term) ||
        m.manager_name.toLowerCase().includes(term) ||
        m.email.toLowerCase().includes(term) ||
        (m.office_location && m.office_location.toLowerCase().includes(term)) ||
        (m.bio && m.bio.toLowerCase().includes(term))
      );
    }

    setFilteredManagers(result);
  }, [searchTerm, selectedType, managers]);

  const handleCopyTemplate = (manager) => {
    const template = `Subject: [StudentHub Notice Request] for ${manager.space_name}

Hello ${manager.manager_name},

I would like to request publishing an announcement on the ${manager.space_name} digital notice board on StudentHub:

• Notice Title: [Your Announcement Title]
• Category: [Academic / Event / Opportunity / Exam / General]
• Target Audience: [e.g. 2nd & 3rd Year Students]
• Description: [Provide full announcement details here]
• Event / Expiry Date: [Date or "No Expiry"]
• Attachment Link: [Google Drive / PDF Link if any]
• Submitted By: [Your Name, Roll No / Department, Contact]

Thank you!`;

    navigator.clipboard.writeText(template);
    setCopiedId(manager.space_id);
    setTimeout(() => setCopiedId(null), 3000);
  };

  return (
    <div className="container page-section">
      {/* Header Banner */}
      <div style={{
        background: '#ffffff',
        border: '1px solid #d6dce1',
        borderRadius: '5px',
        padding: '2.5rem 2rem',
        marginBottom: '2rem',
        boxShadow: 'none'
      }}>
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: '0.45rem', background: '#f1f5f9', padding: '0.35rem 0.85rem', borderRadius: '20px', marginBottom: '0.75rem' }}>
          <Users size={15} color="#4f46e5" />
          <span style={{ fontSize: '0.8rem', fontWeight: 600, color: '#4f46e5', letterSpacing: '0.04em' }}>
            STUDENT ASSISTANCE & NOTICE PUBLICATION
          </span>
        </div>
        <h1 style={{ fontSize: '1.65rem', color: '#24374a', fontWeight: 650, marginBottom: '0.6rem' }}>
          Contact Space Managers
        </h1>
        <p style={{ color: '#596775', fontSize: '1.05rem', maxWidth: '780px', lineHeight: '1.6' }}>
          Need to publish an announcement, project callout, or departmental update? 
          Find the authorized representative for your digital notice board below to submit your notice.
        </p>
      </div>

      {/* Copy Toast Banner */}
      {copiedId && (
        <div style={{
          background: '#f0fdf4',
          border: '1px solid #bbf7d0',
          color: '#166534',
          padding: '0.85rem 1.25rem',
          borderRadius: '5px',
          marginBottom: '1.5rem',
          display: 'flex',
          alignItems: 'center',
          gap: '0.6rem',
          fontSize: '0.9rem',
          boxShadow: 'none'
        }}>
          <Check size={18} color="#16a34a" />
          <span><strong>Notice Submission Template Copied!</strong> Paste it directly into your email to send to the Space Manager.</span>
        </div>
      )}

      {/* Search & Filter Toolbar */}
      <div style={{
        background: '#ffffff',
        padding: '1.25rem',
        borderRadius: '5px',
        border: '1px solid #d6dce1',
        marginBottom: '2rem',
        boxShadow: 'none'
      }}>
        <div style={{ position: 'relative', marginBottom: '1rem' }}>
          <Search size={18} style={{ position: 'absolute', left: '14px', top: '12px', color: '#94a3b8' }} />
          <input
            type="text"
            className="input-field"
            placeholder="Search by department, manager name, email, or campus office..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={{ paddingLeft: '2.5rem' }}
          />
        </div>

        {/* Filter Pills */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.45rem' }}>
          {filterTypes.map((t) => (
            <button
              key={t.value}
              onClick={() => setSelectedType(t.value)}
              className="btn btn-sm"
              style={{
                background: selectedType === t.value ? '#24374a' : '#ffffff',
                color: selectedType === t.value ? '#ffffff' : '#475569',
                border: '1px solid',
                borderColor: selectedType === t.value ? '#24374a' : '#cbd5e1'
              }}
            >
              {t.label}
            </button>
          ))}
        </div>
      </div>

      {/* Directory Grid */}
      {loading ? (
        <div className="empty-state">Loading Space Managers directory...</div>
      ) : filteredManagers.length === 0 ? (
        <div className="empty-state">
          <h3 style={{ color: '#24374a' }}>No matching representatives found</h3>
          <p>Try searching with another keyword or resetting the category filter.</p>
        </div>
      ) : (
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fill, minmax(360px, 1fr))',
          gap: '1.5rem'
        }}>
          {filteredManagers.map((mgr) => (
            <div
              key={mgr.space_id}
              className="card"
              style={{
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                padding: '1.6rem',
                border: '1px solid #d6dce1',
                borderRadius: '5px',
                background: '#ffffff',
                boxShadow: 'none',
                transition: 'transform 0.15s ease, box-shadow 0.15s ease'
              }}
            >
              <div>
                {/* Header: Space & Type */}
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.75rem', gap: '0.5rem' }}>
                  <span className="badge badge-space" style={{ fontSize: '0.75rem' }}>
                    {mgr.space_type.replace('_', ' ')}
                  </span>
                  <span style={{ fontSize: '0.75rem', color: '#596775' }}>
                    {mgr.notices_count} live notice{mgr.notices_count !== 1 ? 's' : ''}
                  </span>
                </div>

                <h3 style={{ fontSize: '1.25rem', color: '#24374a', fontWeight: 650, marginBottom: '0.35rem' }}>
                  {mgr.space_name}
                </h3>
                <p style={{ fontSize: '0.85rem', color: '#596775', marginBottom: '1.25rem', lineHeight: '1.4' }}>
                  {mgr.space_description}
                </p>

                {/* Manager Contact Block */}
                <div style={{
                  background: '#f4f5f6',
                  border: '1px solid #d6dce1',
                  borderRadius: '5px',
                  padding: '1rem',
                  marginBottom: '1.25rem'
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem' }}>
                    <div style={{
                      background: '#e0e7ff',
                      color: '#4f46e5',
                      width: '40px',
                      height: '40px',
                      borderRadius: '50%',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontWeight: 700,
                      fontSize: '1rem',
                      flexShrink: 0
                    }}>
                      {mgr.manager_name.charAt(0)}
                    </div>
                    <div>
                      <h4 style={{ fontSize: '0.98rem', color: '#24374a', fontWeight: 700, marginBottom: '0.1rem' }}>
                        {mgr.manager_name}
                      </h4>
                      <span style={{ fontSize: '0.75rem', color: '#596775' }}>
                        @{mgr.manager_username}
                      </span>
                    </div>
                  </div>

                  {/* Email */}
                  <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.45rem', fontSize: '0.85rem' }}>
                    <Mail size={15} color="#4f46e5" style={{ flexShrink: 0 }} />
                    <a
                      href={`mailto:${mgr.email}?subject=%5BStudentHub%20Notice%20Request%5D%20-%20${encodeURIComponent(mgr.space_name)}`}
                      style={{ color: '#315b7d', textDecoration: 'none', wordBreak: 'break-all', fontWeight: 500 }}
                    >
                      {mgr.email}
                    </a>
                  </div>

                  {/* Campus Office */}
                  {mgr.office_location && (
                    <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '0.85rem', color: '#475569' }}>
                      <MapPin size={15} color="#596775" style={{ flexShrink: 0 }} />
                      <span>{mgr.office_location}</span>
                    </div>
                  )}
                </div>

                {/* Simple Bio / Scope */}
                {mgr.bio && (
                  <div style={{ marginBottom: '1.25rem' }}>
                    <span style={{ fontSize: '0.72rem', fontWeight: 700, color: '#94a3b8', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                      Representative Bio & Guidelines
                    </span>
                    <p style={{ fontSize: '0.84rem', color: '#475569', lineHeight: '1.5', marginTop: '0.25rem' }}>
                      {mgr.bio}
                    </p>
                  </div>
                )}
              </div>

              {/* Action Buttons */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', borderTop: '1px solid #f1f5f9', paddingTop: '1rem', marginTop: '0.5rem' }}>
                <div style={{ display: 'flex', gap: '0.5rem' }}>
                  <a
                    href={`mailto:${mgr.email}?subject=%5BStudentHub%20Notice%20Request%5D%20-%20${encodeURIComponent(mgr.space_name)}`}
                    className="btn btn-primary btn-sm"
                    style={{ flex: 1, display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: '0.4rem', textDecoration: 'none' }}
                  >
                    <Mail size={14} /> Send Email
                  </a>

                  <button
                    onClick={() => handleCopyTemplate(mgr)}
                    className="btn btn-secondary btn-sm"
                    title="Copy pre-formatted notice request template"
                    style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}
                  >
                    {copiedId === mgr.space_id ? <Check size={14} color="#16a34a" /> : <Copy size={14} />}
                    {copiedId === mgr.space_id ? 'Copied' : 'Template'}
                  </button>
                </div>

                <Link
                  to={`/spaces/${mgr.space_id}`}
                  style={{
                    fontSize: '0.82rem',
                    color: '#596775',
                    textAlign: 'center',
                    textDecoration: 'none',
                    display: 'flex',
                    alignItems: 'center',
                    justifyContent: 'center',
                    gap: '0.3rem',
                    padding: '0.3rem 0'
                  }}
                >
                  View live {mgr.space_name} board <ArrowRight size={13} />
                </Link>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
