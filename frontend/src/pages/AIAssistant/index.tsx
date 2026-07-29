import { useEffect, useMemo, useState, useRef, type FormEvent } from 'react';
import { useParams } from 'react-router-dom';
import { Card } from '@/components/common/Card';
import { Button } from '@/components/common/Button';
import { Input } from '@/components/common/Input';
import { EmptyState } from '@/components/common/EmptyState';
import { LoadingSpinner } from '@/components/common/LoadingSpinner';
import { Avatar } from '@/components/common/Avatar';
import { HintCard } from '@/components/student/HintCard';
import { useAuthStore } from '@/stores/authStore';
import { aiService } from '@/services/ai';
import type { ChatMessage, AIDiagnosis } from '@/types/models';
import { MessageSquare, Send, Sparkles } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

function mergeMessages(localMessages: ChatMessage[], remoteMessages: ChatMessage[]) {
  const seen = new Set<string>();
  return [...localMessages, ...remoteMessages]
    .filter((msg) => {
      const key = `${msg.role}|${msg.timestamp}|${msg.content}`;
      if (seen.has(key)) return false;
      seen.add(key);
      return true;
    })
    .sort((a, b) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime());
}

function readSavedMessages(key: string): ChatMessage[] {
  try {
    const raw = localStorage.getItem(key);
    const parsed = raw ? JSON.parse(raw) : [];
    return Array.isArray(parsed)
      ? parsed.filter((msg) => !String(msg?.content || '').includes('???'))
      : [];
  } catch {
    return [];
  }
}

function saveMessages(key: string, messages: ChatMessage[]) {
  localStorage.setItem(key, JSON.stringify(messages.slice(-80)));
}

export default function AIAssistantPage() {
  const { submissionId } = useParams<{ submissionId?: string }>();
  const user = useAuthStore((s) => s.user);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);
  const [diagnosis, setDiagnosis] = useState<AIDiagnosis | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const storageKey = useMemo(
    () => `ai_chat_history_${user?.id || 'guest'}_${submissionId || 'general'}`,
    [submissionId, user?.id],
  );

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  useEffect(() => {
    async function load() {
      setInitialLoading(true);
      const localMessages = readSavedMessages(storageKey);
      setMessages(localMessages);

      try {
        let nextMessages = localMessages;
        if (user?.id) {
          const history = await aiService.getHistory(user.id, submissionId).catch(() => []);
          nextMessages = mergeMessages(localMessages, history || []);
        }

        if (submissionId) {
          const diag = await aiService.getDiagnosis(submissionId).catch(() => null);
          if (diag) {
            setDiagnosis(diag);
            const hasDiagnosis = nextMessages.some((msg) => msg.id === `diag-${diag.id}`);
            if (!hasDiagnosis) {
              nextMessages = mergeMessages(nextMessages, [
                {
                  id: `diag-${diag.id}`,
                  role: 'assistant',
                  content: `## ${diag.diagnosis}\n\n${diag.question ? `**思考问题：** ${diag.question}` : ''}\n\n${diag.hint}`,
                  hintLevel: diag.hintLevel,
                  knowledgePoints: diag.knowledgePoints,
                  timestamp: diag.createdAt,
                },
              ]);
            }
          }
        }

        setMessages(nextMessages);
        saveMessages(storageKey, nextMessages);
      } finally {
        setInitialLoading(false);
      }
    }
    load();
  }, [storageKey, submissionId, user?.id]);

  function appendAndSave(next: ChatMessage[]) {
    setMessages(next);
    saveMessages(storageKey, next);
  }

  async function handleSend(e: FormEvent) {
    e.preventDefault();
    if (!input.trim() || !user) return;

    const studentMsg: ChatMessage = {
      id: `student-${Date.now().toString(36)}`,
      role: 'student',
      content: input.trim(),
      timestamp: new Date().toISOString(),
    };

    const withStudent = [...messages, studentMsg];
    appendAndSave(withStudent);
    setInput('');
    setLoading(true);

    try {
      const reply = await aiService.chat({
        studentId: user.id,
        submissionId,
        message: studentMsg.content,
        currentHintLevel: diagnosis?.hintLevel,
      });
      appendAndSave([...withStudent, reply]);
    } catch {
      appendAndSave([...withStudent, {
        id: `err-${Date.now().toString(36)}`,
        role: 'assistant',
        content: '抱歉，AI 服务暂时不可用。你可以把题目、代码和错误信息一起发给我，我会继续帮你排查。',
        timestamp: new Date().toISOString(),
      }]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-4 h-[calc(100vh-9rem)] flex flex-col max-w-3xl mx-auto">
      <Card padding="md" className="!p-4 flex items-center gap-3">
        <Sparkles size={20} className="text-gold-500" />
        <h1 className="font-display text-navy-800">AI 编程助教</h1>
        <span className="text-xs text-navy-400 ml-auto">分层提示 · 持续追问 · 按用户保存记录</span>
      </Card>

      <div className="flex-1 overflow-y-auto space-y-4 min-h-0 pr-1">
        {initialLoading ? (
          <div className="flex justify-center py-16"><LoadingSpinner size="lg" /></div>
        ) : messages.length === 0 ? (
          <EmptyState
            icon={<MessageSquare size={48} strokeWidth={1.5} className="text-navy-300" />}
            title="开始 AI 对话"
            description="提交代码后，AI助教会结合测评结果分析错误；普通提问也会按当前用户保存记录。"
          />
        ) : (
          messages.map((msg) => (
            <div key={msg.id} className={`flex gap-3 ${msg.role === 'student' ? 'justify-end' : ''}`}>
              {msg.role === 'assistant' && (
                <div className="shrink-0">
                  <div className="w-8 h-8 rounded-full bg-gold-500 flex items-center justify-center">
                    <Sparkles size={14} className="text-white" />
                  </div>
                </div>
              )}
              <div className={`max-w-[80%] ${msg.role === 'student' ? 'order-first' : ''}`}>
                {msg.role === 'student' ? (
                  <div className="bg-navy-800 text-white px-4 py-2.5 rounded-2xl rounded-br-md text-sm">
                    {msg.content}
                  </div>
                ) : (
                  <div className="bg-white border border-navy-100 px-4 py-3 rounded-2xl rounded-bl-md">
                    <div className="prose prose-sm max-w-none">
                      <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
                    </div>
                    {msg.hintLevel && msg.hintLevel > 0 && (
                      <HintCard
                        hint=""
                        hintLevel={msg.hintLevel}
                        knowledgePoints={msg.knowledgePoints}
                      />
                    )}
                  </div>
                )}
                <p className="text-xs text-navy-400 mt-1 px-2">
                  {new Date(msg.timestamp).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })}
                </p>
              </div>
              {msg.role === 'student' && <Avatar name={user?.name || '我'} size="sm" />}
            </div>
          ))
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={handleSend} className="flex gap-3">
        <Input
          placeholder="向AI助教提问..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={loading}
        />
        <Button type="submit" disabled={!input.trim() || loading}>
          {loading ? <LoadingSpinner size="sm" /> : <Send size={18} />}
        </Button>
      </form>
    </div>
  );
}
