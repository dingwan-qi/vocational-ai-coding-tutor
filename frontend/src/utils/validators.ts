// ── 邮箱验证 ──
export function isValidEmail(email: string): boolean {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

// ── 密码验证（至少6位） ──
export function isValidPassword(password: string): boolean {
  return password.length >= 6;
}

// ── 姓名验证 ──
export function isValidName(name: string): boolean {
  return name.trim().length >= 2 && name.trim().length <= 30;
}

// ── 表单验证结果 ──
export interface ValidationResult {
  valid: boolean;
  errors: Record<string, string>;
}

export function validateLoginForm(email: string, password: string): ValidationResult {
  const errors: Record<string, string> = {};
  if (!email.trim()) errors.email = '请输入邮箱';
  else if (!isValidEmail(email)) errors.email = '邮箱格式不正确';
  if (!password) errors.password = '请输入密码';
  else if (!isValidPassword(password)) errors.password = '密码至少6位';
  return { valid: Object.keys(errors).length === 0, errors };
}

export function validateRegisterForm(
  name: string,
  email: string,
  password: string,
  confirmPassword: string,
): ValidationResult {
  const errors: Record<string, string> = {};
  if (!name.trim()) errors.name = '请输入姓名';
  else if (!isValidName(name)) errors.name = '姓名需2-30个字符';
  if (!email.trim()) errors.email = '请输入邮箱';
  else if (!isValidEmail(email)) errors.email = '邮箱格式不正确';
  if (!password) errors.password = '请输入密码';
  else if (!isValidPassword(password)) errors.password = '密码至少6位';
  if (password !== confirmPassword) errors.confirmPassword = '两次密码输入不一致';
  return { valid: Object.keys(errors).length === 0, errors };
}
