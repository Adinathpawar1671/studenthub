import {CampusBrowse,CampusDetail,CampusForm,StudentLogin,CampusAccount} from './pages/Campus';
import React from 'react';
import {StaffLayout} from './components/StaffLayout';
import {SpaceRequests} from './pages/admin/SpaceRequests';
import {ChangePassword} from './pages/ChangePassword';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { Navbar } from './components/Navbar';
import { Footer } from './components/Footer';

// Public Pages
import { Home } from './pages/Home';
import {SavedNotices} from './pages/SavedNotices';
import { Spaces } from './pages/Spaces';
import { SpaceDetail } from './pages/SpaceDetail';
import { NoticeDetail } from './pages/NoticeDetail';
import { SearchNotices } from './pages/SearchNotices';
import { RequestSpace } from './pages/RequestSpace';
import { ManagersDirectory } from './pages/ManagersDirectory';

// Manager Pages
import { ManagerLogin } from './pages/manager/ManagerLogin';
import { ManagerDashboard } from './pages/manager/ManagerDashboard';
import { CreateNotice } from './pages/manager/CreateNotice';
import { EditNotice } from './pages/manager/EditNotice';

// Admin Pages
import { AdminLogin } from './pages/admin/AdminLogin';
import { AdminDashboard } from './pages/admin/AdminDashboard';
import { ManageSpaces } from './pages/admin/ManageSpaces';
import { ManageManagers } from './pages/admin/ManageManagers';
import { AllNotices } from './pages/admin/AllNotices';

// Protected Route Wrapper for Space Managers
const ManagerRoute = ({ children }) => {
  const { user, loading } = useAuth();
  if (loading) return <div className="container page-section empty-state">Authenticating session...</div>;
  if (!user || (user.role !== 'SPACE_MANAGER' && user.role !== 'SUPER_ADMIN')) {
    return <Navigate to="/manager/login" replace />;
  }
  if(user.must_change_password) return <Navigate to="/change-password" replace />;
  return children;
};

// Protected Route Wrapper for Super Admin
const AdminRoute = ({ children }) => {
  const { user, loading } = useAuth();
  if (loading) return <div className="container page-section empty-state">Authenticating session...</div>;
  if (!user || user.role !== 'SUPER_ADMIN') {
    return <Navigate to="/admin/login" replace />;
  }
  if(user.must_change_password) return <Navigate to="/change-password" replace />;
  return children;
};

function AppContent() {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', minHeight: '100vh' }}>
      <Navbar />
      <main style={{ flex: 1 }}>
        <StaffLayout><Routes>
          <Route path="/campus" element={<CampusBrowse/>}/>
          <Route path="/campus/:kind" element={<CampusBrowse/>}/>
          <Route path="/campus/item/:id" element={<CampusDetail/>}/>
          <Route path="/campus/new/:kind" element={<CampusForm/>}/>
          <Route path="/campus/edit/:kind/:id" element={<CampusForm/>}/>
          <Route path="/campus/account" element={<CampusAccount/>}/>
          <Route path="/student/login" element={<StudentLogin/>}/>
          <Route path="/saved" element={<SavedNotices/>}/>
          <Route path="/admin/space-requests" element={<AdminRoute><SpaceRequests/></AdminRoute>}/>
          <Route path="/change-password" element={<ChangePassword/>}/>
          {/* Public Routes */}
          <Route path="/" element={<Home />} />
          <Route path="/spaces" element={<Spaces />} />
          <Route path="/spaces/:spaceId" element={<SpaceDetail />} />
          <Route path="/notices/:noticeId" element={<NoticeDetail />} />
          <Route path="/search" element={<SearchNotices />} />
          <Route path="/request-space" element={<RequestSpace />} />
          <Route path="/managers" element={<ManagersDirectory />} />
          <Route path="/contact-managers" element={<ManagersDirectory />} />

          {/* Manager Routes */}
          <Route path="/manager/login" element={<ManagerLogin />} />
          <Route
            path="/manager/dashboard"
            element={
              <ManagerRoute>
                <ManagerDashboard />
              </ManagerRoute>
            }
          />
          <Route
            path="/manager/notices/new"
            element={
              <ManagerRoute>
                <CreateNotice />
              </ManagerRoute>
            }
          />
          <Route
            path="/manager/notices/:noticeId/edit"
            element={
              <ManagerRoute>
                <EditNotice />
              </ManagerRoute>
            }
          />

          {/* Admin Routes */}
          <Route path="/admin/login" element={<AdminLogin />} />
          <Route
            path="/admin/dashboard"
            element={
              <AdminRoute>
                <AdminDashboard />
              </AdminRoute>
            }
          />
          <Route
            path="/admin/spaces"
            element={
              <AdminRoute>
                <ManageSpaces />
              </AdminRoute>
            }
          />
          <Route
            path="/admin/managers"
            element={
              <AdminRoute>
                <ManageManagers />
              </AdminRoute>
            }
          />
          <Route
            path="/admin/notices"
            element={
              <AdminRoute>
                <AllNotices />
              </AdminRoute>
            }
          />

          {/* Fallback */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes></StaffLayout>
      </main>
      <Footer />
    </div>
  );
}

export default function App() {
  return (
    <AuthProvider>
      <Router>
        <AppContent />
      </Router>
    </AuthProvider>
  );
}
