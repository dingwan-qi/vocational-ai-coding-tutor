import { NavLink, useLocation } from 'react-router-dom';
import {
  LayoutDashboard, BookOpen, Code2, MessageSquare, GitBranch,
  User, BookX, FolderOpen, ChevronLeft,
} from 'lucide-react';
import { useAppStore } from '@/stores/appStore';
import { useIsMobile } from '@/hooks/useMediaQuery';

const menuItems = [
  { path: '/', label: '学习仪表盘', icon: LayoutDashboard },
  { path: '/courses', label: '课程中心', icon: BookOpen },
  { path: '/tasks', label: '任务列表', icon: Code2 },
  { path: '/ai-assistant', label: 'AI助手', icon: MessageSquare },
  { path: '/agents', label: '多Agent演示', icon: GitBranch },
  { path: '/profile', label: '学习画像', icon: User },
  { path: '/error-book', label: '错题本', icon: BookX },
  { path: '/resources', label: '资源中心', icon: FolderOpen },
];

export function Sidebar() {
  const { sidebarOpen, setSidebarOpen } = useAppStore();
  const isMobile = useIsMobile();

  if (isMobile && !sidebarOpen) return null;

  return (
    <>
      {/* 绉诲姩绔伄缃?*/}
      {isMobile && sidebarOpen && (
        <div className="fixed inset-0 bg-black/40 z-40" onClick={() => setSidebarOpen(false)} />
      )}

      <aside
        className={`
          fixed top-16 left-0 z-40 h-[calc(100vh-4rem)] bg-white border-r border-navy-100
          transition-all duration-300 overflow-y-auto
          ${isMobile ? 'w-64 shadow-2xl' : sidebarOpen ? 'w-64' : 'w-0 lg:w-20'}
        `}
      >
        {/* 鎶樺彔鎸夐挳 */}
        {!isMobile && (
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="absolute -right-3 top-6 w-6 h-6 bg-white border border-navy-200 rounded-full flex items-center justify-center text-navy-400 hover:text-navy-600 shadow-sm"
          >
            <ChevronLeft size={14} className={`transition-transform ${!sidebarOpen ? 'rotate-180' : ''}`} />
          </button>
        )}

        <nav className={`p-3 space-y-1 ${!sidebarOpen && !isMobile ? 'px-2' : ''}`}>
          {menuItems.map((item) => (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === '/'}
              onClick={() => isMobile && setSidebarOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200 ${
                  isActive
                    ? 'bg-navy-800 text-white shadow-md'
                    : 'text-navy-600 hover:bg-cream-200 hover:text-navy-800'
                } ${!sidebarOpen && !isMobile ? 'justify-center px-2' : ''}`
              }
            >
              <item.icon size={20} strokeWidth={1.8} />
              {(sidebarOpen || isMobile) && <span>{item.label}</span>}
            </NavLink>
          ))}
        </nav>
      </aside>
    </>
  );
}
