import React from 'react';
import Topbar from './Topbar';

const AppShell: React.FC<{ title: string; children: React.ReactNode }> = ({ title, children }) => {
  return (
    <div className="app-shell min-h-screen dark">
      <Topbar title={title} />
      <main className="page-enter mx-auto max-w-[1400px] px-4 pl-9 py-6 sm:px-6 sm:pl-10 sm:py-8">{children}</main>
    </div>
  );
};

export default AppShell;
