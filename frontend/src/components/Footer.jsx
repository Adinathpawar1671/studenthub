import React from 'react';
import { Link } from 'react-router-dom';

export const Footer = () => {
  return (
    <footer style={{
      background: '#ffffff',
      borderTop: '1px solid #e2e8f0',
      padding: '2.5rem 0 1.5rem 0',
      marginTop: 'auto',
      color: '#64748b'
    }}>
      <div className="container">
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '2rem', marginBottom: '2rem' }}>
          <div>
            <h4 style={{ color: '#0f172a', marginBottom: '0.75rem', fontFamily: 'inherit', fontWeight: 700 }}>StudentHub</h4>
            <p style={{ fontSize: '0.875rem', lineHeight: '1.6' }}>
              A student-developed campus notice board for departments, communities and students.
            </p>
          </div>

          <div>
            <h4 style={{ color: '#0f172a', marginBottom: '0.75rem', fontFamily: 'inherit', fontWeight: 700 }}>Quick Links</h4>
            <ul style={{ listStyle: 'none', padding: 0, fontSize: '0.875rem', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              <li><Link to="/spaces" style={{ color: '#475569' }}>Explore Spaces</Link></li>
              <li><Link to="/search" style={{ color: '#475569' }}>Search Notices</Link></li>
              <li><Link to="/managers" style={{ color: '#475569' }}>Contact Managers</Link></li>
              <li><Link to="/request-space" style={{ color: '#475569' }}>Request a Space</Link></li>
            </ul>
          </div>

          <div>
            <h4 style={{ color: '#0f172a', marginBottom: '0.75rem', fontFamily: 'inherit', fontWeight: 700 }}>Space Managers</h4>
            <ul style={{ listStyle: 'none', padding: 0, fontSize: '0.875rem', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              <li><Link to="/manager/login" style={{ color: '#475569' }}>Manager Portal</Link></li>
              <li><Link to="/admin/login" style={{ color: '#475569' }}>Super Admin Access</Link></li>
            </ul>
          </div>
        </div>

        <div style={{
          borderTop: '1px solid #f1f5f9',
          paddingTop: '1.25rem',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '0.5rem',
          fontSize: '0.8rem',
          color: '#94a3b8'
        }}>
          <p>StudentHub · Academic project · Fergusson College, Pune</p>
          <p>FC Pune Campus Edition</p>
        </div>
      </div>
    </footer>
  );
};
