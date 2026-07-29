interface Column<T> {
  key: string;
  title: string;
  render?: (record: T) => React.ReactNode;
  width?: string;
  align?: 'left' | 'center' | 'right';
}

interface TableProps<T> {
  columns: Column<T>[];
  dataSource: T[];
  rowKey: (record: T) => string;
  loading?: boolean;
  emptyText?: string;
  onRowClick?: (record: T) => void;
}

export function Table<T extends Record<string, unknown>>({
  columns,
  dataSource,
  rowKey,
  loading = false,
  emptyText = '暂无数据',
  onRowClick,
}: TableProps<T>) {
  if (loading) {
    return (
      <div className="bg-white rounded-xl border border-navy-100 overflow-hidden">
        <div className="p-8 space-y-3">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="skeleton-pulse h-10 w-full" />
          ))}
        </div>
      </div>
    );
  }

  if (dataSource.length === 0) {
    return (
      <div className="bg-white rounded-xl border border-navy-100 p-12 text-center text-navy-400">
        {emptyText}
      </div>
    );
  }

  return (
    <div className="bg-white rounded-xl border border-navy-100 overflow-hidden overflow-x-auto">
      <table className="w-full">
        <thead>
          <tr className="border-b border-navy-100 bg-cream-50">
            {columns.map((col) => (
              <th
                key={col.key}
                className={`px-4 py-3 text-xs font-semibold text-navy-500 uppercase tracking-wider whitespace-nowrap text-${col.align || 'left'}`}
                style={{ width: col.width }}
              >
                {col.title}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {dataSource.map((record) => (
            <tr
              key={rowKey(record)}
              onClick={() => onRowClick?.(record)}
              className={`border-b border-navy-50 last:border-0 transition-colors ${
                onRowClick ? 'hover:bg-cream-50 cursor-pointer' : ''
              }`}
            >
              {columns.map((col) => (
                <td key={col.key} className={`px-4 py-3 text-sm text-navy-700 text-${col.align || 'left'}`}>
                  {col.render ? col.render(record) : String(record[col.key] ?? '')}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
