import { ChevronRight, Home } from 'lucide-react';
import { Link } from 'react-router-dom';

interface BreadcrumbItem {
  label: string;
  path?: string;
}

interface BreadcrumbProps {
  items: BreadcrumbItem[];
}

export function Breadcrumb({ items }: BreadcrumbProps) {
  return (
    <nav className="flex items-center gap-1.5 text-sm text-navy-400 mb-4">
      <Link to="/" className="hover:text-navy-600 transition-colors">
        <Home size={15} />
      </Link>
      {items.map((item, i) => (
        <span key={i} className="flex items-center gap-1.5">
          <ChevronRight size={14} />
          {item.path ? (
            <Link to={item.path} className="hover:text-navy-600 transition-colors">
              {item.label}
            </Link>
          ) : (
            <span className="text-navy-600 font-medium">{item.label}</span>
          )}
        </span>
      ))}
    </nav>
  );
}
