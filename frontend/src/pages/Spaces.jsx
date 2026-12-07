import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../api/client';
import { Building2, BookOpen, Home as HomeIcon, HelpCircle, Briefcase, Calendar, LayoutGrid, Search, ArrowRight } from 'lucide-react';

export const Spaces = () => {
  const [spaces, setSpaces] = useState([]);
  const [filteredSpaces, setFilteredSpaces] = useState([]);
  const [selectedType, setSelectedType] = useState('ALL');
  const [searchTerm, setSearchTerm] = useState('');
  const [loading, setLoading] = useState(true);

  const categories = [
    { label: 'All Spaces', value: 'ALL' },
    { label: 'College Notices', value: 'COLLEGE' },
    { label: 'Departments', value: 'DEPARTMENT' },
    { label: 'Academic & Notes', value: 'ACADEMIC' },
    { label: 'Accommodation', value: 'ACCOMMODATION' },
    { label: 'Lost & Found', value: 'LOST_AND_FOUND' },
    { label: 'Opportunities', value: 'OPPORTUNITIES' },
    { label: 'Events & Fests', value: 'EVENTS' },
    { label: 'Communities', value: 'STUDENT_COMMUNITY' },
    { label: 'Marketplace / General', value: 'GENERAL' },
  ];

  useEffect(() => {
    const fetchSpaces = async () => {
      try {
        const res = await api.get('/spaces');
        setSpaces(res.data);
        setFilteredSpaces(res.data);
      } catch (err) {
        console.error('Failed to load spaces:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchSpaces();
  }, []);

  useEffect(() => {
    let result = spaces;

    if (selectedType !== 'ALL') {
      result = result.filter(s => s.type === selectedType);
    }

    if (searchTerm.trim()) {
      const term = searchTerm.toLowerCase();
      result = result.filter(s => s.name.toLowerCase().includes(term) || s.description.toLowerCase().includes(term));
    }

    setFilteredSpaces(result);
  }, [selectedType, searchTerm, spaces]);

  const getSpaceIcon = (type) => {
    switch (type) {
      case 'COLLEGE': return <Building2 size={20} color="#24374a" />;
      case 'DEPARTMENT': return <BookOpen size={20} color="#315b7d" />;
      case 'ACCOMMODATION': return <HomeIcon size={20} color="#16a34a" />;
      case 'LOST_AND_FOUND': return <HelpCircle size={20} color="#d97706" />;
      case 'OPPORTUNITIES': return <Briefcase size={20} color="#7c3aed" />;
      case 'EVENTS': return <Calendar size={20} color="#ea580c" />;
      default: return <LayoutGrid size={20} color="#475569" />;
    }
  };

  return (
    <div className="container page-section">
      <div style={{ textAlign: 'left', marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '1.65rem', marginBottom: '0.4rem', color: '#24374a' }}>Notice boards</h1>
        <p style={{ color: '#596775', maxWidth: '600px', margin: '0 auto', fontSize: '0.95rem' }}>
          Select any Space below to view active notices, academic circulars, exam schedules, and community updates.
        </p>
      </div>

      {/* Filter Bar */}
      <div style={{
        background: '#ffffff',
        padding: '1.25rem',
        borderRadius: '5px',
        border: '1px solid #d6dce1',
        marginBottom: '2rem',
        boxShadow: 'none'
      }}>
        {/* Search input */}
        <div style={{ position: 'relative', marginBottom: '1rem' }}>
          <Search size={18} style={{ position: 'absolute', left: '12px', top: '11px', color: '#94a3b8' }} />
          <input
            type="text"
            className="input-field"
            placeholder="Filter spaces by name or keyword..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            style={{ paddingLeft: '2.4rem' }}
          />
        </div>

        {/* Category Pills */}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
          {categories.map((cat) => (
            <button
              key={cat.value}
              onClick={() => setSelectedType(cat.value)}
              className="btn btn-sm"
              style={{
                background: selectedType === cat.value ? '#24374a' : '#ffffff',
                color: selectedType === cat.value ? '#ffffff' : '#475569',
                border: '1px solid',
                borderColor: selectedType === cat.value ? '#24374a' : '#cbd5e1'
              }}
            >
              {cat.label}
            </button>
          ))}
        </div>
      </div>

      {/* Spaces Grid */}
      {loading ? (
        <div className="empty-state">Loading Spaces...</div>
      ) : filteredSpaces.length === 0 ? (
        <div className="empty-state">
          No Spaces match the selected category or search filter.
        </div>
      ) : (
        <div className="grid-spaces">
          {filteredSpaces.map((space) => (
            <Link
              key={space.id}
              to={`/spaces/${space.id}`}
              className="card card-hover"
              style={{
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                textDecoration: 'none',
                padding: '1.25rem'
              }}
            >
              <div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', marginBottom: '0.75rem' }}>
                  <div style={{
                    background: '#f4f5f6',
                    border: '1px solid #d6dce1',
                    padding: '0.5rem',
                    borderRadius: '8px'
                  }}>
                    {getSpaceIcon(space.type)}
                  </div>
                  <div>
                    <h3 style={{ fontSize: '1.05rem', color: '#24374a', fontWeight: 700 }}>{space.name}</h3>
                    <span style={{ fontSize: '0.7rem', color: '#315b7d', fontWeight: 600 }}>
                      {space.type.replace('_', ' ')}
                    </span>
                  </div>
                </div>
                <p style={{ fontSize: '0.825rem', color: '#596775', lineHeight: '1.5' }}>
                  {space.description}
                </p>
              </div>

              <div style={{
                marginTop: '1rem',
                paddingTop: '0.65rem',
                borderTop: '1px solid #f1f5f9',
                fontSize: '0.78rem',
                color: '#315b7d',
                fontWeight: 600,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between'
              }}>
                <span>Browse Board</span>
                <ArrowRight size={13} />
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
};
