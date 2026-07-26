import { useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/common/Button';
import { Input } from '@/components/common/Input';
import { useAuth } from '@/hooks/useAuth';
import { validateLoginForm } from '@/utils/validators';
import { LogIn } from 'lucide-react';

export default function LoginPage() {
  const { login, clearError } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);
  const [apiError, setApiError] = useState('');

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setApiError('');
    clearError();

    const validation = validateLoginForm(email, password);
    if (!validation.valid) {
      setErrors(validation.errors);
      return;
    }
    setErrors({});
    setLoading(true);

    try {
      await login({ email, password });
    } catch (err) {
      const msg = err instanceof Error ? err.message : '登录失败，请重试';
      setApiError(msg);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <div className="mb-8 text-center lg:text-left">
        <h2 className="text-3xl font-display text-navy-800 mb-2">欢迎回来</h2>
        <p className="text-navy-500">登录你的账户，继续编程学习之旅</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-5">
        {apiError && (
          <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-600">
            {apiError}
          </div>
        )}

        <Input
          label="邮箱"
          type="email"
          placeholder="your@email.com"
          value={email}
          onChange={(e) => { setEmail(e.target.value); setErrors((prev) => ({ ...prev, email: '' })); }}
          error={errors.email}
        />

        <Input
          label="密码"
          type="password"
          placeholder="请输入密码"
          value={password}
          onChange={(e) => { setPassword(e.target.value); setErrors((prev) => ({ ...prev, password: '' })); }}
          error={errors.password}
        />

        <Button type="submit" className="w-full" size="lg" loading={loading}>
          <LogIn size={18} />
          登录
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-navy-500">
        还没有账户？{' '}
        <Link to="/register" className="text-gold-600 font-medium hover:text-gold-700">
          立即注册
        </Link>
      </p>
    </div>
  );
}
