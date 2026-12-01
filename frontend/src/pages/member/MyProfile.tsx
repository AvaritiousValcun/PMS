import React from 'react';
import AppShell from '@/layouts/AppShell';
import { useAuth } from '@/store/AuthContext';
import MemberProfile from '../shared/MemberProfile';

// Thin wrapper: reuses the read-only MemberProfile view (built for staff
// browsing any member) pinned to the logged-in member's own record.
const MyProfile: React.FC = () => {
  const { user } = useAuth();
  if (!user?.member_id) {
    return (
      <AppShell title="My Profile">
        <div className="rounded-xl border border-red-800 bg-red-900/20 p-4 text-sm text-red-300">
          No member profile is linked to this login. Contact an administrator.
        </div>
      </AppShell>
    );
  }
  return <MemberProfile basePath="/member" memberId={user.member_id} backLabel="Back to dashboard" />;
};

export default MyProfile;
