import { useEffect, useState, useCallback, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Editor, { type OnMount, type OnChange } from '@monaco-editor/react';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/common/Button';
import { Select } from '@/components/common/Select';
import { Breadcrumb } from '@/components/layout/Breadcrumb';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { ErrorState } from '@/components/common/ErrorState';
import { taskService } from '@/services/tasks';
import { submissionService } from '@/services/submissions';
import { useAuthStore } from '@/stores/authStore';
import { useAppStore } from '@/stores/appStore';
import type { Task } from '@/types/models';
import { TASK_TYPE_LANGUAGES, LANGUAGE_TEMPLATES } from '@/constants';
import { LANGUAGE_LABELS, TaskType, Language } from '@/types/enums';
import { getCachedCode, setCachedCode } from '@/utils/helpers';
import { Play, Send, Loader2, RotateCcw, ChevronLeft } from 'lucide-react';

export default function EditorPage() {
  const { taskId } = useParams<{ taskId: string }>();
  const navigate = useNavigate();
  const user = useAuthStore((s) => s.user);
  const addToast = useAppStore((s) => s.addToast);

  const [task, setTask] = useState<Task | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [code, setCode] = useState('');
  const [language, setLanguage] = useState<Language>(Language.PYTHON);
  const [submitting, setSubmitting] = useState(false);
  const [running, setRunning] = useState(false);
  const editorRef = useRef<Parameters<OnMount>[0] | null>(null);

  // 加载任务数据
  useEffect(() => {
    async function load() {
      if (!taskId) return;
      setLoading(true);
      try {
        const taskData = await taskService.getById(taskId);
        setTask(taskData);
        const lang = taskData.language as Language;
        setLanguage(lang);

        // 加载缓存代码或模板
        const cached = getCachedCode(taskId);
        if (cached) {
          setCode(cached);
        } else if (taskData.template) {
          setCode(taskData.template);
        } else {
          setCode(LANGUAGE_TEMPLATES[lang] || '');
        }
      } catch (err) {
        setError(err instanceof Error ? err.message : '加载失败');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [taskId]);

  // 获取可选语言列表
  const availableLanguages = task
    ? TASK_TYPE_LANGUAGES[task.taskType as TaskType] || Object.values(Language)
    : Object.values(Language);

  const languageOptions = availableLanguages.map((l) => ({ value: l, label: LANGUAGE_LABELS[l] }));

  // Monaco 挂载
  const handleEditorMount: OnMount = (editor) => {
    editorRef.current = editor;
    editor.focus();
  };

  // 代码变更处理
  const handleCodeChange: OnChange = (value) => {
    const newCode = value || '';
    setCode(newCode);
    if (taskId) setCachedCode(taskId, newCode);
  };

  // 切换语言
  function handleLanguageChange(lang: Language) {
    const currentCache = code;
    setLanguage(lang);
    const cached = getCachedCode(`${taskId}_${lang}`);
    if (cached) {
      setCode(cached);
    } else {
      setCode(LANGUAGE_TEMPLATES[lang] || '');
    }
    // 保存旧语言代码
    if (taskId && currentCache) setCachedCode(`${taskId}_${language}`, currentCache);
  }

  // 运行代码
  async function handleRun() {
    if (!task || !user) return;
    setRunning(true);
    try {
      const submission = await submissionService.create({
        studentId: String(user.id),
        taskId: String(task.id),
        taskType: task.taskType,
        language,
        sourceCode: code,
        submitType: 'run',
        submittedAt: new Date().toISOString(),
      });
      addToast('success', '代码已提交运行');
      navigate(`/submissions/${submission.id}`);
    } catch (err) {
      addToast('error', err instanceof Error ? err.message : '运行失败');
    } finally {
      setRunning(false);
    }
  }

  // 正式提交
  async function handleSubmit() {
    if (!task || !user) return;
    setSubmitting(true);
    try {
      const submission = await submissionService.create({
        studentId: String(user.id),
        taskId: String(task.id),
        taskType: task.taskType,
        language,
        sourceCode: code,
        submitType: 'submit',
        submittedAt: new Date().toISOString(),
      });
      addToast('success', '提交成功，正在进行测评');
      navigate(`/submissions/${submission.id}`);
    } catch (err) {
      addToast('error', err instanceof Error ? err.message : '提交失败');
    } finally {
      setSubmitting(false);
    }
  }

  function handleReset() {
    if (task?.template) {
      setCode(task.template);
    } else {
      setCode(LANGUAGE_TEMPLATES[language] || '');
    }
    if (taskId) setCachedCode(taskId, '');
  }

  if (loading) return <div className="flex justify-center py-16"><LoadingSpinner size="lg" /></div>;
  if (error) return <ErrorState message={error} onRetry={() => window.location.reload()} />;
  if (!task) return <ErrorState title="任务不存在" />;

  return (
    <div className="space-y-4 h-[calc(100vh-9rem)] flex flex-col">
      {/* 顶部栏 */}
      <div>
        <Breadcrumb items={[
          { label: '任务列表', path: '/tasks' },
          { label: task.title, path: `/tasks/${task.id}` },
          { label: '代码编辑器' },
        ]} />
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <Button variant="ghost" size="sm" onClick={() => navigate(`/tasks/${task.id}`)}>
              <ChevronLeft size={16} />
            </Button>
            <h1 className="text-lg font-display text-navy-800 truncate">{task.title}</h1>
          </div>
          <div className="flex items-center gap-3">
            <Select
              options={languageOptions}
              value={language}
              onChange={(e) => handleLanguageChange(e.target.value as Language)}
              className="w-36"
            />
            <Button variant="ghost" size="sm" onClick={handleReset}>
              <RotateCcw size={14} /> 重置
            </Button>
            <Button variant="outline" onClick={handleRun} loading={running} disabled={submitting}>
              <Play size={16} /> 运行
            </Button>
            <Button onClick={handleSubmit} loading={submitting} disabled={running}>
              <Send size={16} /> 提交
            </Button>
          </div>
        </div>
      </div>

      {/* 编辑器区域 */}
      <div className="flex-1 min-h-0 bg-white rounded-xl border border-navy-200 overflow-hidden">
        <Editor
          height="100%"
          language={language === 'html-css-js' ? 'html' : language}
          value={code}
          onChange={handleCodeChange}
          onMount={handleEditorMount}
          theme="vs"
          options={{
            fontSize: 14,
            fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
            minimap: { enabled: false },
            lineNumbers: 'on',
            scrollBeyondLastLine: false,
            wordWrap: 'on',
            tabSize: 2,
            automaticLayout: true,
            bracketPairColorization: { enabled: true },
            padding: { top: 16 },
            suggest: { showKeywords: true },
          }}
          loading={<LoadingSpinner />}
        />
      </div>

      {/* 底部状态栏 */}
      <Card padding="sm" className="!p-3">
        <div className="flex items-center justify-between text-xs text-navy-400">
          <div className="flex items-center gap-4">
            <span>语言: {LANGUAGE_LABELS[language]}</span>
            <span>行数: {code.split('\n').length}</span>
            <span>字符: {code.length}</span>
          </div>
          <span>代码自动缓存，无需担心丢失</span>
        </div>
      </Card>
    </div>
  );
}
