import { Outlet } from 'react-router-dom';
import { Navbar } from './Navbar';
import { Sidebar } from './Sidebar';
import { Footer } from './Footer';
import { ToastContainer } from '@/components/common/Toast';
import { useAppStore } from '@/stores/appStore';
import { useIsMobile } from '@/hooks/useMediaQuery';

export function MainLayout() {
  const sidebarOpen = useAppStore((s) => s.sidebarOpen);
  const isMobile = useIsMobile();

  return (
    <div className="min-h-screen flex flex-col bg-cream-100">
      <Navbar />
      <div className="flex flex-1">
        <Sidebar />
        <main
          className={`
            flex-1 transition-all duration-300 min-h-[calc(100vh-4rem)]
            ${isMobile ? 'ml-0' : sidebarOpen ? 'ml-64' : 'ml-20'}
          `}
        >
          <div className="p-4 lg:p-6 max-w-7xl mx-auto w-full">
            <Outlet />
          </div>
          <Footer />
        </main>
      </div>
      <ToastContainer />
    </div>
  );
}
