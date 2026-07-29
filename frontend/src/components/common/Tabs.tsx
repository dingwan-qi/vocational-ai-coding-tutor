interface Tab {
  key: string;
  label: string;
  count?: number;
}

interface TabsProps {
  tabs: Tab[];
  activeKey: string;
  onChange: (key: string) => void;
}

export function Tabs({ tabs, activeKey, onChange }: TabsProps) {
  return (
    <div className="flex border-b border-navy-200">
      {tabs.map((tab) => (
        <button
          key={tab.key}
          onClick={() => onChange(tab.key)}
          className={`
            px-5 py-3 text-sm font-medium border-b-2 -mb-px transition-colors
            ${
              activeKey === tab.key
                ? 'border-navy-800 text-navy-800'
                : 'border-transparent text-navy-400 hover:text-navy-600'
            }
          `}
        >
          {tab.label}
          {tab.count !== undefined && (
            <span className="ml-2 px-1.5 py-0.5 text-xs bg-navy-100 rounded-full">{tab.count}</span>
          )}
        </button>
      ))}
    </div>
  );
}
