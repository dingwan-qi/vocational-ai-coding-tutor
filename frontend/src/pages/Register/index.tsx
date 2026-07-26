import { useState, type FormEvent } from 'react';
import { Link } from 'react-router-dom';
import { Button } from '@/components/common/Button';
import { Input } from '@/components/common/Input';
import { useAuth } from '@/hooks/useAuth';
import { validateRegisterForm } from '@/utils/validators';
import { UserPlus } from 'lucide-react';

export default function RegisterPage() {
  const { register } = useAuth();
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);
  const [apiError, setApiError] = useState('');

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    setApiError('');

    const validation = validateRegisterForm(name, email, password, confirmPassword);
    if (!validation.valid) {
      setErrors(validation.errors);
      return;
    }
    setErrors({});
    setLoading(true);

    try {
      await register({ name, email, password });
    } catch (err) {
      const msg = err instanceof Error ? err.message : '注册失败，请重试';
      setApiError(msg);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <div className="mb-8 text-center lg:text-left">
        <h2 className="text-3xl font-display text-navy-800 mb-2">创建账户</h2>
        <p className="text-navy-500">开启你的智能编程学习之旅</p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-5">
        {apiError && (
          <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-600">
            {apiError}
          </div>
        )}

        <Input
          label="姓名"
          placeholder="请输入姓名"
          value={name}
          onChange={(e) => { setName(e.target.value); setErrors((prev) => ({ ...prev, name: '' })); }}
          error={errors.name}
        />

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
          placeholder="至少6位密码"
          value={password}
          onChange={(e) => { setPassword(e.target.value); setErrors((prev) => ({ ...prev, password: '' })); }}
          error={errors.password}
        />

        <Input
          label="确认密码"
          type="password"
          placeholder="再次输入密码"
          value={confirmPassword}
          onChange={(e) => { setConfirmPassword(e.target.value); setErrors((prev) => ({ ...prev, confirmPassword: '' })); }}
          error={errors.confirmPassword}
        />

        <Button type="submit" className="w-full" size="lg" loading={loading}>
          <UserPlus size={18} />
          注册
        </Button>
      </form>

      <p className="mt-6 text-center text-sm text-navy-500">
        已有账户？{' '}
        <Link to="/login" className="text-gold-600 font-medium hover:text-gold-700">
          立即登录
        </Link>
      </p>
    </div>
  );
}
