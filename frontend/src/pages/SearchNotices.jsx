import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import api from '../api/client';
import { NoticeCard } from '../components/NoticeCard';
import { Search, RefreshCw } from 'lucide-react';

export const SearchNotices = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialQuery = searchParams.get('q') || '';
  const initialImportant = searchParams.get('important') === 'true';

  const [query, setQuery] = useState(initialQuery);
  const [spaces, setSpaces] = useState([]);
  const [selectedSpace, setSelectedSpace] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('');
  const [includeExpired, setIncludeExpired] = useState(false);
  const [page,setPage]=useState(1);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);

  const categories = [
    { label: 'All Categories', value: '' },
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
    const fetchSpaces = async () => {
      try {
        const res = await api.get('/spaces');
        setSpaces(res.data);
      } catch (err) {
        console.error('Failed to load spaces:', err);
      }
    };
    fetchSpaces();
  }, []);

  const executeSearch = async () => {
    setLoading(true);
    try {
      let url = `/notices/search?q=${encodeURIComponent(query)}&include_expired=${includeExpired}&page=${page}&limit=20`;
      if (selectedCategory) url += `&category=${selectedCategory}`;
      if (selectedSpace) url += `&space_id=${selectedSpace}`;

      const res = await api.get(url);
      let data = res.data;

      if (initialImportant) {
        data = data.filter(n => n.is_important);
      }

      setResults(data);
    } catch (err) {
      console.error('Search failed:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    executeSearch();
  }, [query, selectedCategory, selectedSpace, includeExpired, page]);

  const handleSearchForm = (e) => {
    e.preventDefault();
    executeSearch();
  };

  return (
    <div className="container page-section">
      <div style={{display:"flex",gap:12,alignItems:"center"}}><button className="btn" disabled={page===1||loading} onClick={()=>setPage(p=>p-1)}>Previous</button><span>Page {page}</span><button className="btn" disabled={results.length<20||loading} onClick={()=>setPage(p=>p+1)}>Next</button></div>
      <div style={{ textAlign: 'left', marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '1.65rem', marginBottom: '0.4rem', color: '#24374a' }}>Search Notice Board</h1>
        <p style={{ color: '#596775', fontSize: '0.95rem' }}>Search across all department announcements, exam notices, and campus updates.</p>
      </div>

      {/* Search & Filter Bar */}
      <div style={{
        background: '#ffffff',
        padding: '1.5rem',
        borderRadius: '5px',
        border: '1px solid #d6dce1',
        marginBottom: '2rem',
        boxShadow: 'none'
      }}>
        <form onSubmit={handleSearchForm} style={{ marginBottom: '1.25rem' }}>
          <div style={{ display: 'flex', gap: '0.75rem' }}>
            <div style={{ flex: 1, position: 'relative' }}>
              <Search size={18} style={{ position: 'absolute', left: '12px', top: '12px', color: '#94a3b8' }} />
              <input
                type="text"
                className="input-field"
                placeholder="Search keywords (e.g. 'exam', 'workshop', 'timetable', 'notes')..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                style={{ paddingLeft: '2.5rem' }}
              />
            </div>
            <button type="submit" className="btn btn-primary">
              Search
            </button>
          </div>
        </form>

        {/* Filter Selects */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem', alignItems: 'center' }}>
          <div>
            <label className="form-label">Filter by Space</label>
            <select
              className="input-field"
              value={selectedSpace}
              onChange={(e) => setSelectedSpace(e.target.value)}
            >
              <option value="">All Spaces</option>
              {spaces.map((s) => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
          </div>

          <div>
            <label className="form-label">Filter by Category</label>
            <select
              className="input-field"
              value={selectedCategory}
              onChange={(e) => setSelectedCategory(e.target.value)}
            >
              {categories.map((c) => (
                <option key={c.value} value={c.value}>{c.label}</option>
              ))}
            </select>
          </div>

          <div style={{ paddingTop: '1.5rem' }}>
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
        </div>
      </div>

      {/* Results */}
      <div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.25rem' }}>
          <h2 style={{ fontSize: '1.25rem', color: '#24374a' }}>
            Search Results ({results.length})
          </h2>
          {loading && <RefreshCw size={16} className="animate-spin" color="#24374a" />}
        </div>

        {loading ? (
          <div className="empty-state">Searching notices...</div>
        ) : results.length === 0 ? (
          <div className="empty-state">
            <h3 style={{ color: '#24374a' }}>No matching notices found</h3>
            <p>Try searching for a different keyword or adjusting your filter selection.</p>
          </div>
        ) : (
          <div className="grid-cards">
            {results.map((notice) => (
              <NoticeCard key={notice.id} notice={notice} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
