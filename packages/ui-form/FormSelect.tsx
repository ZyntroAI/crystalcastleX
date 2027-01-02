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
    <div style={{ marginBottom: '1rem' }}>
      {label && <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{label}</label>}
      <select
        {...register(name)}
        {...rest}
        style={{
          width: '100%',
          padding: '0.5rem',
          borderRadius: '4px',
          border: errorMessage ? '1px solid red' : '1px solid #ccc',
        }}
      >
        <option value="">-- กรุณาเลือก --</option>
        {options.map((opt) => (
          <option key={opt.value} value={opt.value}>{opt.label}</option>
        ))}
      </select>
      {errorMessage && <span style={{ color: 'red', fontSize: '0.85rem' }}>{errorMessage}</span>}
    </div>
  );
}
