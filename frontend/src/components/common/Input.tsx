import { forwardRef, type InputHTMLAttributes } from 'react';

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
  helperText?: string;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ label, error, helperText, className = '', id, ...props }, ref) => {
    const inputId = id || label?.replace(/\s/g, '-').toLowerCase();
    return (
      <div className="w-full">
        {label && (
          <label htmlFor={inputId} className="block text-sm font-medium text-navy-700 mb-1.5">
            {label}
          </label>
        )}
        <input
          ref={ref}
          id={inputId}
          className={`
            w-full px-4 py-2.5 text-sm text-navy-800 bg-white border rounded-lg
            placeholder:text-navy-300
            transition-colors duration-200
            focus:outline-none focus:ring-2 focus:ring-gold-500 focus:border-transparent
            disabled:bg-cream-200 disabled:cursor-not-allowed
            ${error ? 'border-red-400 focus:ring-red-400' : 'border-navy-200 hover:border-navy-300'}
            ${className}
          `}
          {...props}
        />
        {error && <p className="mt-1.5 text-xs text-red-500">{error}</p>}
        {helperText && !error && <p className="mt-1.5 text-xs text-navy-400">{helperText}</p>}
      </div>
    );
  },
);

Input.displayName = 'Input';
