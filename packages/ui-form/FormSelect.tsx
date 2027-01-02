import React from 'react';
import { useFormContext, FieldPath, FieldValues } from 'react-hook-form';

export interface SelectOption {
  label: string;
  value: string | number;
}

interface FormSelectProps<TFieldValues extends FieldValues>
  extends React.SelectHTMLAttributes<HTMLSelectElement> {
  name: FieldPath<TFieldValues>;
  label?: string;
  options: SelectOption[];
}

export function FormSelect<TFieldValues extends FieldValues = FieldValues>({
  name,
  label,
  options,
  ...rest
}: FormSelectProps<TFieldValues>) {
  const { register, formState: { errors } } = useFormContext<TFieldValues>();
  const errorMessage = errors[name]?.message as string | undefined;

  return (
    <div className="mb-4">
      {label && <label className="block font-semibold mb-1">{label}</label>}
      <select
        {...register(name)}
        {...rest}
        className={`w-full px-2 py-2 rounded border ${errorMessage ? 'border-red-500' : 'border-gray-300'}`}
      >
        <option value="">-- กรุณาเลือก --</option>
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>{opt.label}</option>
        ))}
      </select>
      {errorMessage && <span className="block mt-1 text-red-500 text-sm">{errorMessage}</span>}
    </div>
  );
}
