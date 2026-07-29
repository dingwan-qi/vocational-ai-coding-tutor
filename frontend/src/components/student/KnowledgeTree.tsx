import type { KnowledgeMastery } from '@/types/models';
import { ProgressBar } from './ProgressBar';

interface KnowledgeTreeProps {
  items: KnowledgeMastery[];
}

export function KnowledgeTree({ items }: KnowledgeTreeProps) {
  const safeItems = Array.isArray(items) ? items : [];
  const displayName = (name: string) => {
    const value = String(name || '').trim();
    return /[?锟鈹鎬绋璇]/.test(value) ? '代码调试' : value;
  };
  const weakItems = safeItems
    .filter((item) => item.mastery < 60)
    .sort((a, b) => a.mastery - b.mastery);

  const strongItems = safeItems
    .filter((item) => item.mastery >= 60)
    .sort((a, b) => b.mastery - a.mastery);

  return (
    <div className="space-y-6">
      {weakItems.length > 0 && (
        <div>
          <h4 className="text-sm font-medium text-red-600 mb-3">
            薄弱知识点（{weakItems.length} 个）
          </h4>
          <div className="space-y-3">
            {weakItems.map((item) => (
              <div key={item.knowledgePoint} className="bg-red-50/50 rounded-lg p-3">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-sm font-medium text-navy-700">{displayName(item.knowledgePoint)}</span>
                  <span className="text-xs text-navy-400">
                    错误 {item.errorCount} 次 · 正确率 {Math.round(item.correctRate)}%
                  </span>
                </div>
                <ProgressBar value={item.mastery} size="sm" color="red" showPercent={false} />
              </div>
            ))}
          </div>
        </div>
      )}

      <div>
        <h4 className="text-sm font-medium text-green-600 mb-3">
          已掌握知识点（{strongItems.length} 个）
        </h4>
        <div className="space-y-2">
          {strongItems.length > 0 ? strongItems.map((item) => (
            <div key={item.knowledgePoint} className="flex items-center justify-between py-1">
              <span className="text-sm text-navy-600">{displayName(item.knowledgePoint)}</span>
              <span className="text-xs font-medium text-green-600">{Math.round(item.mastery)}%</span>
            </div>
          )) : (
            <p className="text-sm text-navy-400">继续完成练习后，这里会显示已掌握的知识点。</p>
          )}
        </div>
      </div>
    </div>
  );
}
