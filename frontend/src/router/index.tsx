import { HashRouter, Routes, Route } from 'react-router-dom';
import { AuthGuard, GuestGuard } from './AuthGuard';
import { MainLayout } from '@/components/layout/MainLayout';
import { AuthLayout } from '@/components/layout/AuthLayout';
import { lazy, Suspense } from 'react';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';

// ── 懒加载页面 ──
const Login = lazy(() => import('@/pages/Login'));
const Register = lazy(() => import('@/pages/Register'));
const Dashboard = lazy(() => import('@/pages/Dashboard'));
const CourseList = lazy(() => import('@/pages/Courses/CourseList'));
const CourseDetail = lazy(() => import('@/pages/Courses/CourseDetail'));
const TaskList = lazy(() => import('@/pages/Tasks/TaskList'));
const TaskDetail = lazy(() => import('@/pages/Tasks/TaskDetail'));
const Editor = lazy(() => import('@/pages/Editor'));
const SubmissionResult = lazy(() => import('@/pages/SubmissionResult'));
const AIAssistant = lazy(() => import('@/pages/AIAssistant'));
const AgentDemo = lazy(() => import('@/pages/AgentDemo'));
const Profile = lazy(() => import('@/pages/Profile'));
const ErrorBook = lazy(() => import('@/pages/ErrorBook'));
const Resources = lazy(() => import('@/pages/Resources'));

function PageLoader() {
  return (
    <div className="flex items-center justify-center min-h-[60vh]">
      <LoadingSpinner size="lg" />
    </div>
  );
}

export default function AppRouter() {
  return (
    <HashRouter>
      <Suspense fallback={<PageLoader />}>
        <Routes>
          {/* ── 认证页面（无导航栏） ── */}
          <Route
            path="/login"
            element={
              <GuestGuard>
                <AuthLayout>
                  <Login />
                </AuthLayout>
              </GuestGuard>
            }
          />
          <Route
            path="/register"
            element={
              <GuestGuard>
                <AuthLayout>
                  <Register />
                </AuthLayout>
              </GuestGuard>
            }
          />

          {/* ── 学生端主页面（带导航栏） ── */}
          <Route
            element={
              <AuthGuard>
                <MainLayout />
              </AuthGuard>
            }
          >
            <Route path="/" element={<Dashboard />} />
            <Route path="/courses" element={<CourseList />} />
            <Route path="/courses/:id" element={<CourseDetail />} />
            <Route path="/tasks" element={<TaskList />} />
            <Route path="/tasks/:id" element={<TaskDetail />} />
            <Route path="/editor/:taskId" element={<Editor />} />
            <Route path="/submissions/:id" element={<SubmissionResult />} />
            <Route path="/ai-assistant" element={<AIAssistant />} />
            <Route path="/ai-assistant/:submissionId" element={<AIAssistant />} />
            <Route path="/agents" element={<AgentDemo />} />
            <Route path="/profile" element={<Profile />} />
            <Route path="/error-book" element={<ErrorBook />} />
            <Route path="/resources" element={<Resources />} />
          </Route>

          {/* ── 404 ── */}
          <Route path="*" element={<NotFound />} />
        </Routes>
      </Suspense>
    </HashRouter>
  );
}

function NotFound() {
  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-cream-100">
      <h1 className="text-6xl font-display text-navy-800 mb-4">404</h1>
      <p className="text-navy-400 mb-8">页面未找到</p>
      <a href="#/" className="px-6 py-3 bg-navy-800 text-white rounded-lg hover:bg-navy-700 transition-colors">
        返回首页
      </a>
    </div>
  );
}
