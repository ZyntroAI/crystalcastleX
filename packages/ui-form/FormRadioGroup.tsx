import React from 'react';
import { useFormContext, FieldPath, FieldValues } from 'react-hook-form';

export interface RadioOption {
  label: string;
  value: string;
}

interface FormRadioGroupProps<TFieldValues extends FieldValues> {
  name: FieldPath<TFieldValues>;
  label?: string;
  options: RadioOption[];
}

export function FormRadioGroup<TFieldValues extends FieldValues = FieldValues>({
  name,
  label,
  options
}: FormRadioGroupProps<TFieldValues>) {
  const { register, formState: { errors } } = useFormContext<TFieldValues>();
  const errorMessage = errors[name]?.message as string | undefined;

  return (
    <div style={{ marginBottom: '1rem' }}>
      {label && <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.5rem' }}>{label}</label>}
      <div style={{ display: 'flex', gap: '1rem' }}>
        {options.map((opt) => (
          <label key={opt.value} style={{ display: 'flex', alignItems: 'center', gap: '0.25rem' }}>
            <input type="radio" value={opt.value} {...register(name)} />
            {opt.label}
          </label>
        ))}
      </div>
      {errorMessage && <span style={{ color: 'red', fontSize: '0.85rem', display: 'block' }}>{errorMessage}</span>}
    </div>
  );
}
