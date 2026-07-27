interface AuthLayoutProps {
  children: React.ReactNode;
}

export function AuthLayout({ children }: AuthLayoutProps) {
  return (
    <div className="min-h-screen flex bg-cream-100">
      {/* 左侧品牌区域 */}
      <div className="hidden lg:flex lg:w-1/2 bg-navy-800 relative overflow-hidden">
        <div className="absolute inset-0 opacity-10">
          <div className="absolute top-20 left-10 w-80 h-80 bg-gold-500 rounded-full blur-3xl" />
          <div className="absolute bottom-10 right-10 w-96 h-96 bg-gold-500 rounded-full blur-3xl" />
        </div>
        <div className="relative z-10 flex flex-col justify-center px-16 text-white">
          <div className="w-16 h-16 bg-gold-500 rounded-2xl flex items-center justify-center mb-8">
            <span className="text-navy-800 font-display text-2xl">P</span>
          </div>
          <h1 className="text-4xl font-display mb-4 leading-tight">
            编程智能评测<br />与个性化AI助教
          </h1>
          <p className="text-lg text-navy-200 leading-relaxed">
            面向职业教育的智能编程学习平台。
            在线编写代码，AI智能诊断，个性化学习路径，助你高效掌握编程技能。
          </p>
          <div className="mt-12 flex gap-8 text-sm text-navy-300">
            <div>
              <div className="text-2xl font-display text-gold-400">5+</div>
              <div>编程语言支持</div>
            </div>
            <div>
              <div className="text-2xl font-display text-gold-400">AI</div>
              <div>智能辅导</div>
            </div>
            <div>
              <div className="text-2xl font-display text-gold-400">24/7</div>
              <div>随时学习</div>
            </div>
          </div>
        </div>
      </div>
      {/* 右侧表单区域 */}
      <div className="flex-1 flex items-center justify-center p-8">
        <div className="w-full max-w-md">{children}</div>
      </div>
    </div>
  );
}
