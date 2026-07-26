// 模拟：认证-登录
exports.main = async (event) => {
  const { email, password } = JSON.parse(event.body || '{}');
  if (!email || !password) {
    return { code: 400, message: '邮箱和密码不能为空', data: null, timestamp: new Date().toISOString() };
  }
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: {
      token: 'mock_token_' + Date.now(),
      user: { id: 'stu_001', name: '张同学', email, role: 'student', avatar: '' },
    },
  };
};
