import React from 'react';
import { useFormContext, FieldPath, FieldValues } from 'react-hook-form';

interface FormCheckboxProps<TFieldValues extends FieldValues> {
  name: FieldPath<TFieldValues>;
  label?: string;
}

export function FormCheckbox<TFieldValues extends FieldValues = FieldValues>({
  name,
  label
}: FormCheckboxProps<TFieldValues>) {
  const { register, formState: { errors } } = useFormContext<TFieldValues>();
  const errorMessage = errors[name]?.message as string | undefined;

  return (
    <div style={{ marginBottom: '1rem' }}>
      <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
        <input type="checkbox" {...register(name)} />
        {label}
      </label>
      {errorMessage && <span style={{ color: 'red', fontSize: '0.85rem', display: 'block' }}>{errorMessage}</span>}
    </div>
  );
}
