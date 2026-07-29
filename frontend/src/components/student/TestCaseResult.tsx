import type { TestCaseResult as TestCaseResultType } from '@/types/models';
import { Check, X, Eye, EyeOff } from 'lucide-react';

interface TestCaseResultProps {
  result: TestCaseResultType;
  index: number;
}

export function TestCaseResult({ result, index }: TestCaseResultProps) {
  const passed = result.passed ?? ['PASSED', 'ACCEPTED', 'SUCCESS', 'OK'].includes(String(result.status || '').toUpperCase());

  return (
    <div className={`rounded-lg border p-4 transition-colors ${
      passed
        ? 'border-green-200 bg-green-50/50'
        : 'border-red-200 bg-red-50/50'
    }`}>
      <div className="flex items-center gap-2 mb-2">
        {passed ? (
          <Check size={16} className="text-green-500" />
        ) : (
          <X size={16} className="text-red-500" />
        )}
        <span className={`text-sm font-medium ${passed ? 'text-green-700' : 'text-red-700'}`}>
          测试用例 #{index + 1}
        </span>
        {result.score !== undefined && (
          <span className="text-xs text-gold-600 font-medium ml-1">({result.score}分)</span>
        )}
        {result.isHidden && (
          <span className="flex items-center gap-1 text-xs text-navy-400">
            <EyeOff size={12} /> 隐藏
          </span>
        )}
      </div>

      {!result.isHidden ? (
        <div className="space-y-2 text-sm">
          {result.input && (
            <div>
              <span className="text-navy-400 text-xs">输入：</span>
              <code className="text-navy-700 bg-cream-200 px-1.5 py-0.5 rounded text-xs">{result.input}</code>
            </div>
          )}
          <div>
            <span className="text-navy-400 text-xs">预期输出：</span>
            <code className="text-navy-700 bg-cream-200 px-1.5 py-0.5 rounded text-xs">{result.expectedOutput}</code>
          </div>
          <div>
            <span className="text-navy-400 text-xs">实际输出：</span>
            <code className={`px-1.5 py-0.5 rounded text-xs ${
              passed ? 'text-green-700 bg-green-100' : 'text-red-700 bg-red-100'
            }`}>{result.actualOutput || '(无输出)'}</code>
          </div>
        </div>
      ) : (
        <p className="text-xs text-navy-400 mt-1">用例结果已隐藏</p>
      )}
    </div>
  );
}
