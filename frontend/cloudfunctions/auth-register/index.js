// 模拟：认证-注册
exports.main = async (event) => {
  const { email, password, name } = JSON.parse(event.body || '{}');
  if (!email || !password || !name) {
    return { code: 400, message: '参数不完整', data: null, timestamp: new Date().toISOString() };
  }
  return {
    code: 200, message: 'success', timestamp: new Date().toISOString(),
    data: {
      token: 'mock_token_' + Date.now(),
      user: { id: 'stu_' + Date.now().toString(36), name, email, role: 'student', avatar: '' },
    },
  };
};
