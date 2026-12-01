import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from '@/store/AuthContext';
import ProtectedRoute from '@/components/ProtectedRoute';
import RouteStage from '@/components/motion/RouteStage';

import LandingPage from './pages/LandingPage';
import Login from './pages/Login';
import NotFound from './pages/shared/NotFound';

import AdminDashboard from './pages/admin/AdminDashboard';
import OfficerDashboard from './pages/officer/OfficerDashboard';
import AuditorDashboard from './pages/auditor/AuditorDashboard';
import MemberDashboard from './pages/member/MemberDashboard';
import MembersPage from './pages/shared/MembersPage';
import MemberProfile from './pages/shared/MemberProfile';
import ContributionsPage from './pages/officer/ContributionsPage';
import CalculatorPage from './pages/shared/CalculatorPage';
import ReportsPage from './pages/shared/ReportsPage';
import AuditLogsPage from './pages/shared/AuditLogsPage';
import RulesPage from './pages/admin/RulesPage';
import UsersPage from './pages/admin/UsersPage';
import AuditorContributionsPage from './pages/auditor/AuditorContributionsPage';
import MemberContributionsPage from './pages/member/MemberContributionsPage';
import MyProfile from './pages/member/MyProfile';
import AssistantPage from './pages/member/AssistantPage';
import ChangePasswordPage from './pages/shared/ChangePasswordPage';
import EmployersPage from './pages/officer/EmployersPage';
import BenefitClaimsPage from './pages/shared/BenefitClaimsPage';
import InterestPage from './pages/admin/InterestPage';
import BeneficiariesPage from './pages/member/BeneficiariesPage';

// Sends an already-authenticated visitor at "/" to their own role's overview.
const RoleHome: React.FC = () => {
  const { user, primaryRole } = useAuth();
  if (!user) return <LandingPage />;
  return <Navigate to={`/${primaryRole}`} replace />;
};

const App: React.FC = () => {
  return (
    <RouteStage>
    <Routes>
      <Route path="/" element={<RoleHome />} />
      <Route path="/login" element={<Login />} />

      <Route path="/change-password" element={<ProtectedRoute><ChangePasswordPage /></ProtectedRoute>} />

      {/* Admin */}
      <Route path="/admin" element={<ProtectedRoute allow={['admin']}><AdminDashboard /></ProtectedRoute>} />
      <Route path="/admin/members" element={<ProtectedRoute allow={['admin']}><MembersPage canManage={false} basePath="/admin/members" /></ProtectedRoute>} />
      <Route path="/admin/members/:id" element={<ProtectedRoute allow={['admin']}><MemberProfile basePath="/admin/members" /></ProtectedRoute>} />
      <Route path="/admin/rules" element={<ProtectedRoute allow={['admin']}><RulesPage /></ProtectedRoute>} />
      <Route path="/admin/claims" element={<ProtectedRoute allow={['admin']}><BenefitClaimsPage mode="admin" /></ProtectedRoute>} />
      <Route path="/admin/interest" element={<ProtectedRoute allow={['admin']}><InterestPage /></ProtectedRoute>} />
      <Route path="/admin/users" element={<ProtectedRoute allow={['admin']}><UsersPage /></ProtectedRoute>} />
      <Route path="/admin/audit-logs" element={<ProtectedRoute allow={['admin']}><AuditLogsPage /></ProtectedRoute>} />

      {/* Officer */}
      <Route path="/officer" element={<ProtectedRoute allow={['officer']}><OfficerDashboard /></ProtectedRoute>} />
      <Route path="/officer/members" element={<ProtectedRoute allow={['officer']}><MembersPage canManage basePath="/officer/members" /></ProtectedRoute>} />
      <Route path="/officer/members/:id" element={<ProtectedRoute allow={['officer']}><MemberProfile basePath="/officer/members" /></ProtectedRoute>} />
      <Route path="/officer/contributions" element={<ProtectedRoute allow={['officer']}><ContributionsPage /></ProtectedRoute>} />
      <Route path="/officer/employers" element={<ProtectedRoute allow={['officer']}><EmployersPage /></ProtectedRoute>} />
      <Route path="/officer/claims" element={<ProtectedRoute allow={['officer']}><BenefitClaimsPage mode="officer" /></ProtectedRoute>} />
      <Route path="/officer/calculator" element={<ProtectedRoute allow={['officer']}><CalculatorPage canChooseMember /></ProtectedRoute>} />
      <Route path="/officer/reports" element={<ProtectedRoute allow={['officer']}><ReportsPage scope="staff" /></ProtectedRoute>} />

      {/* Auditor */}
      <Route path="/auditor" element={<ProtectedRoute allow={['auditor']}><AuditorDashboard /></ProtectedRoute>} />
      <Route path="/auditor/contributions" element={<ProtectedRoute allow={['auditor']}><AuditorContributionsPage /></ProtectedRoute>} />
      <Route path="/auditor/claims" element={<ProtectedRoute allow={['auditor']}><BenefitClaimsPage mode="auditor" /></ProtectedRoute>} />
      <Route path="/auditor/audit-logs" element={<ProtectedRoute allow={['auditor']}><AuditLogsPage /></ProtectedRoute>} />
      <Route path="/auditor/reports" element={<ProtectedRoute allow={['auditor']}><ReportsPage scope="staff" /></ProtectedRoute>} />

      {/* Member */}
      <Route path="/member" element={<ProtectedRoute allow={['member']}><MemberDashboard /></ProtectedRoute>} />
      <Route path="/member/profile" element={<ProtectedRoute allow={['member']}><MyProfile /></ProtectedRoute>} />
      <Route path="/member/contributions" element={<ProtectedRoute allow={['member']}><MemberContributionsPage /></ProtectedRoute>} />
      <Route path="/member/beneficiaries" element={<ProtectedRoute allow={['member']}><BeneficiariesPage /></ProtectedRoute>} />
      <Route path="/member/calculator" element={<ProtectedRoute allow={['member']}><CalculatorPage canChooseMember={false} /></ProtectedRoute>} />
      <Route path="/member/reports" element={<ProtectedRoute allow={['member']}><ReportsPage scope="personal" /></ProtectedRoute>} />
      <Route path="/member/assistant" element={<ProtectedRoute allow={['member']}><AssistantPage /></ProtectedRoute>} />

      <Route path="*" element={<NotFound />} />
    </Routes>
    </RouteStage>
  );
};

export default App;
