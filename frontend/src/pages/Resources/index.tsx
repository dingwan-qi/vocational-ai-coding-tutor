import { useEffect, useState } from 'react';
import { Card } from '@/components/common/Card';
import { Input } from '@/components/common/Input';
import { Button } from '@/components/common/Button';
import { Select } from '@/components/common/Select';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { EmptyState } from '@/components/common/EmptyState';
import { ErrorState } from '@/components/common/ErrorState';
import { Pagination } from '@/components/common/Pagination';
import { resourceService } from '@/services/resources';
import { courseService } from '@/services/courses';
import type { Resource, Course } from '@/types/models';
import { formatFileSize, timeAgo } from '@/utils/formatters';
import { Search, Download, FileText, FileCode, FileImage, File, ExternalLink } from 'lucide-react';

const FILE_TYPE_ICONS: Record<string, React.ReactNode> = {
  pdf: <FileText size={20} />,
  doc: <FileText size={20} />,
  docx: <FileText size={20} />,
  ppt: <FileText size={20} />,
  pptx: <FileText size={20} />,
  zip: <File size={20} />,
  py: <FileCode size={20} />,
  java: <FileCode size={20} />,
  sql: <FileCode size={20} />,
  html: <FileCode size={20} />,
  css: <FileCode size={20} />,
  js: <FileCode size={20} />,
  png: <FileImage size={20} />,
  jpg: <FileImage size={20} />,
};

export default function ResourcesPage() {
  const [resources, setResources] = useState<Resource[]>([]);
  const [courses, setCourses] = useState<Course[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [keyword, setKeyword] = useState('');
  const [courseId, setCourseId] = useState('');

  useEffect(() => {
    courseService.list({ pageSize: 50 }).then((data) => {
      setCourses(data.items || []);
    }).catch(() => {});
  }, []);

  async function loadResources(p: number = page) {
    setLoading(true);
    setError('');
    try {
      const params: Record<string, unknown> = { page: p, pageSize: 10 };
      if (keyword) params.keyword = keyword;
      if (courseId) params.courseId = courseId;
      const data = await resourceService.list(params);
      setResources(data.items || []);
      setTotal(data.total || 0);
    } catch (err) {
      setError(err instanceof Error ? err.message : '加载失败');
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { loadResources(1); setPage(1); }, [courseId]);

  function handleSearch() { loadResources(1); setPage(1); }

  const courseOptions = [
    { value: '', label: '全部课程' },
    ...courses.map((c) => ({ value: c.id, label: c.name })),
  ];

  function getFileIcon(fileType: string) {
    return FILE_TYPE_ICONS[fileType] || <File size={20} />;
  }

  function getFileTypeColor(fileType: string): string {
    const map: Record<string, string> = {
      pdf: 'bg-red-50 text-red-600',
      doc: 'bg-blue-50 text-blue-600',
      docx: 'bg-blue-50 text-blue-600',
      ppt: 'bg-orange-50 text-orange-600',
      pptx: 'bg-orange-50 text-orange-600',
      zip: 'bg-purple-50 text-purple-600',
      py: 'bg-green-50 text-green-600',
      java: 'bg-amber-50 text-amber-600',
      sql: 'bg-cyan-50 text-cyan-600',
    };
    return map[fileType] || 'bg-gray-50 text-gray-500';
  }

  return (
    <div className="space-y-6">
      <div className="gold-border-left">
        <h1 className="page-title">资源中心</h1>
        <p className="page-subtitle">浏览和下载课程学习资料</p>
      </div>

      {/* 筛选栏 */}
      <Card padding="md">
        <div className="flex flex-col sm:flex-row gap-3">
          <div className="flex-1 relative">
            <Input placeholder="搜索资源..." value={keyword}
              onChange={(e) => setKeyword(e.target.value)}
              onKeyDown={(e) => { if (e.key === 'Enter') handleSearch(); }} />
            <button onClick={handleSearch} className="absolute right-2 top-1/2 -translate-y-1/2 p-1.5 text-navy-400 hover:text-navy-600">
              <Search size={16} />
            </button>
          </div>
          <Select options={courseOptions} value={courseId} onChange={(e) => setCourseId(e.target.value)} className="sm:w-48" />
        </div>
      </Card>

      {/* 资源列表 */}
      {loading ? (
        <div className="flex justify-center py-16"><LoadingSpinner size="lg" /></div>
      ) : error ? (
        <ErrorState message={error} onRetry={() => loadResources()} />
      ) : resources.length === 0 ? (
        <EmptyState title="暂无资源" description="当前筛选条件下没有可用资源" />
      ) : (
        <>
          <div className="space-y-3">
            {resources.map((resource) => (
              <Card key={resource.id} hover padding="md">
                <div className="flex items-center gap-4">
                  <div className={`w-12 h-12 rounded-xl flex items-center justify-center shrink-0 ${getFileTypeColor(resource.fileType)}`}>
                    {getFileIcon(resource.fileType)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-medium text-navy-800 truncate">{resource.title}</h3>
                    <p className="text-xs text-navy-400 mt-0.5 line-clamp-1">{resource.description}</p>
                    <div className="flex items-center gap-3 mt-1.5 text-xs text-navy-400">
                      <span>{resource.courseName}</span>
                      <span>{resource.fileType.toUpperCase()}</span>
                      <span>{formatFileSize(resource.fileSize)}</span>
                      <span>{timeAgo(resource.createdAt)}</span>
                    </div>
                  </div>
                  <a
                    href={resource.downloadUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="shrink-0"
                  >
                    <Button variant="outline" size="sm">
                      <Download size={14} /> 下载
                    </Button>
                  </a>
                </div>
              </Card>
            ))}
          </div>
          <Pagination current={page} total={total} pageSize={10} onChange={(p) => { setPage(p); loadResources(p); }} />
        </>
      )}
    </div>
  );
}
