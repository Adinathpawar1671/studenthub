import React, { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import api from '../api/client';
import { NoticeCard } from '../components/NoticeCard';
import { Building2, Search, Filter, AlertCircle, ArrowLeft, Mail, MapPin } from 'lucide-react';

export const SpaceDetail = () => {
  const { spaceId } = useParams();
  const [space, setSpace] = useState(null);
  const [notices, setNotices] = useState([]);
  const [filteredNotices, setFilteredNotices] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState('ALL');
  const [searchTerm, setSearchTerm] = useState('');
  const [includeExpired, setIncludeExpired] = useState(false);
  const [loading, setLoading] = useState(true);

  const categories = [
    { label: 'All Categories', value: 'ALL' },
    { label: 'Academic', value: 'ACADEMIC' },
    { label: 'Exams', value: 'EXAM' },
    { label: 'Assignments', value: 'ASSIGNMENT' },
    { label: 'Events', value: 'EVENT' },
    { label: 'Opportunities', value: 'OPPORTUNITY' },
    { label: 'Study Material', value: 'STUDY_MATERIAL' },
    { label: 'Accommodation', value: 'ACCOMMODATION' },
    { label: 'Lost & Found', value: 'LOST_AND_FOUND' },
  ];

  useEffect(() => {
    const fetchSpaceData = async () => {
      setLoading(true);
      try {
        const [spaceRes, noticesRes] = await Promise.all([
          api.get(`/spaces/${spaceId}`),
          api.get(`/spaces/${spaceId}/notices?include_expired=${includeExpired}`)
        ]);
        setSpace(spaceRes.data);
        setNotices(noticesRes.data);
      } catch (err) {
        console.error('Failed to load space notices:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchSpaceData();
  }, [spaceId, includeExpired]);

  useEffect(() => {
    let result = notices;

    if (selectedCategory !== 'ALL') {
      result = result.filter(n => n.category === selectedCategory);
    }

    if (searchTerm.trim()) {
      const term = searchTerm.toLowerCase();
      result = result.filter(n => n.title.toLowerCase().includes(term) || n.description.toLowerCase().includes(term));
    }

    setFilteredNotices(result);
  }, [selectedCategory, searchTerm, notices]);

  if (loading && !space) {
    return <div className="container page-section empty-state">Loading Space Notice Board...</div>;
  }

  if (!space) {
    return (
      <div className="container page-section empty-state">
        <h2 style={{ color: '#24374a' }}>Space Not Found</h2>
        <p>The requested digital notice board does not exist or has been disabled.</p>
        <Link to="/spaces" className="btn btn-primary" style={{ marginTop: '1rem' }}>
          Back to All Spaces
        </Link>
      </div>
    );
  }

  const serviceLinks = {LOST_AND_FOUND:["lost"],ACCOMMODATION:["housing"],EVENTS:["events","community"],OPPORTUNITIES:["jobs"],ACADEMIC:["materials","academic"],DEPARTMENT:["academic","materials"],COLLEGE:["academic"],GENERAL:["market"],STUDENT_COMMUNITY:["community","market"]}[space.type] || [];
  const serviceNames={lost:"Lost & Found",housing:"Accommodation",events:"Events",community:"Communities",jobs:"Jobs & internships",materials:"Study materials",academic:"Academic updates",market:"Buy & Sell"};
  const importantNotices = filteredNotices.filter(n => n.is_important && !n.is_expired);
  const regularNotices = filteredNotices.filter(n => !(n.is_important && !n.is_expired));

  return (
    <div className="container page-section">
      {/* Back Button */}
      <Link to="/spaces" style={{ display: 'inline-flex', alignItems: 'center', gap: '0.4rem', color: '#596775', marginBottom: '1.25rem', fontSize: '0.88rem' }}>
        <ArrowLeft size={15} /> Back to Spaces
      </Link>

      {/* Space Header Banner */}
      <div style={{
        background: '#ffffff',
        border: '1px solid #d6dce1',
        borderRadius: '5px',
        padding: '1.75rem',
        marginBottom: '2rem',
        boxShadow: 'none'
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
          <span className="badge badge-space">{space.type.replace('_', ' ')}</span>
          <span style={{ fontSize: '0.8rem', color: '#596775' }}>• {space.college}</span>
        </div>
        <h1 style={{ fontSize: '1.65rem', color: '#24374a', marginBottom: '0.5rem', fontWeight: 650 }}>
          {space.name} Notice Board
        </h1>
        <p style={{ color: '#475569', fontSize: '1rem', maxWidth: '800px', lineHeight: '1.6', marginBottom: '1rem' }}>
          {space.description}
        </p>

        <div className="feature-actions">{serviceLinks.map(k=><Link className="btn btn-secondary" key={k} to={"/campus/"+k}>Browse {serviceNames[k]}</Link>)}</div>
        {/* Space Representative Contact Card */}
        <div style={{
          marginTop: '1.25rem',
          paddingTop: '1.25rem',
          borderTop: '1px solid #f1f5f9',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '1rem'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            <div style={{
              background: '#e0e7ff',
              color: '#4f46e5',
              width: '38px',
              height: '38px',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontWeight: 700,
              fontSize: '0.95rem',
              flexShrink: 0
            }}>
              {space.manager_name ? space.manager_name.charAt(0) : 'R'}
            </div>
            <div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.4rem', flexWrap: 'wrap' }}>
                <span style={{ fontSize: '0.92rem', fontWeight: 700, color: '#24374a' }}>
                  {space.manager_name || 'Department Representative'}
                </span>
                <span style={{ fontSize: '0.75rem', color: '#596775' }}>
                  (Space Manager)
                </span>
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '1rem', fontSize: '0.8rem', color: '#596775', marginTop: '0.15rem', flexWrap: 'wrap' }}>
                {space.manager_email && (
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                    <Mail size={13} color="#4f46e5" /> {space.manager_email}
                  </span>
                )}
                {space.manager_office && (
                  <span style={{ display: 'flex', alignItems: 'center', gap: '0.3rem' }}>
                    <MapPin size={13} color="#596775" /> {space.manager_office}
                  </span>
                )}
              </div>
            </div>
          </div>

          <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
            {space.manager_email && (
              <a
                href={`mailto:${space.manager_email}?subject=%5BStudentHub%20Notice%20Request%5D%20-%20${encodeURIComponent(space.name)}`}
                className="btn btn-secondary btn-sm"
                style={{ textDecoration: 'none', display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}
              >
                <Mail size={13} /> Contact to Post Notice
              </a>
            )}
            <Link
              to="/managers"
              className="btn btn-sm"
              style={{ background: '#f4f5f6', border: '1px solid #cbd5e1', color: '#475569', textDecoration: 'none' }}
            >
              All Managers
            </Link>
          </div>
        </div>
      </div>

      {/* Filters & Search Bar */}
      <div style={{
        background: '#ffffff',
        padding: '1.25rem',
        borderRadius: '5px',
        border: '1px solid #d6dce1',
        marginBottom: '2rem',
        boxShadow: 'none'
      }}>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap', marginBottom: '1rem' }}>
          <div style={{ flex: 1, minWidth: '240px', position: 'relative' }}>
            <Search size={18} style={{ position: 'absolute', left: '12px', top: '11px', color: '#94a3b8' }} />
            <input
              type="text"
              className="input-field"
              placeholder={`Search within ${space.name}...`}
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              style={{ paddingLeft: '2.4rem' }}
            />
          </div>

          <label className="checkbox-group" style={{ fontSize: '0.85rem', color: '#475569' }}>
            <input
              type="checkbox"
              checked={includeExpired}
              onChange={(e) => setIncludeExpired(e.target.checked)}
              style={{ width: '16px', height: '16px', accentColor: '#24374a' }}
            />
            Show Expired Notices
          </label>
        </div>

        {/* Category Pills */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
          {categories.map((cat) => (
            <button
              key={cat.value}
              onClick={() => setSelectedCategory(cat.value)}
              className="btn btn-sm"
              style={{
                background: selectedCategory === cat.value ? '#24374a' : '#ffffff',
                color: selectedCategory === cat.value ? '#ffffff' : '#475569',
                border: '1px solid',
                borderColor: selectedCategory === cat.value ? '#24374a' : '#cbd5e1'
              }}
            >
              {cat.label}
            </button>
          ))}
        </div>
      </div>

      {/* Notice Feed */}
      {loading ? (
        <div className="empty-state">Fetching notices...</div>
      ) : filteredNotices.length === 0 ? (
        <div className="empty-state">
          <h3 style={{ color: '#24374a' }}>No notices found</h3>
          <p>There are no active notices matching your current search or category filter in this Space.</p>
        </div>
      ) : (
        <div>
          {/* Important Notices Section */}
          {importantNotices.length > 0 && (
            <div style={{ marginBottom: '2.5rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.45rem', marginBottom: '1rem' }}>
                <AlertCircle size={18} color="#dc2626" />
                <h2 style={{ fontSize: '1.25rem', color: '#24374a' }}>Important Notices</h2>
              </div>
              <div className="grid-cards">
                {importantNotices.map((notice) => (
                  <NoticeCard key={notice.id} notice={notice} />
                ))}
              </div>
            </div>
          )}

          {/* Regular Notices Section */}
          {regularNotices.length > 0 && (
            <div>
              {importantNotices.length > 0 && (
                <h2 style={{ fontSize: '1.25rem', color: '#24374a', marginBottom: '1rem' }}>General Announcements</h2>
              )}
              <div className="grid-cards">
                {regularNotices.map((notice) => (
                  <NoticeCard key={notice.id} notice={notice} />
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
