import React from 'react';
import { useFormContext, FieldPath, FieldValues } from 'react-hook-form';

interface FormInputProps<TFieldValues extends FieldValues>
  extends React.InputHTMLAttributes<HTMLInputElement> {
  name: FieldPath<TFieldValues>;
  label?: string;
  helperText?: string;
}

export function FormInput<TFieldValues extends FieldValues = FieldValues>({
  name,
  label,
  helperText,
  type = 'text',
  ...rest
}: FormInputProps<TFieldValues>) {
  const { register, formState: { errors } } = useFormContext<TFieldValues>();
  const errorMessage = errors[name]?.message as string | undefined;

  return (
    <div style={{ marginBottom: '1rem' }}>
      {label && (
        <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>
          {label}
        </label>
      )}
      <input
        {...register(name, { valueAsNumber: type === 'number' })}
        {...rest}
        style={{
          width: '100%',
          padding: '0.5rem',
          borderRadius: '4px',
          border: errorMessage ? '1px solid red' : '1px solid #ccc',
        }}
      />
      {helperText && !errorMessage && (
        <small style={{ color: '#666', display: 'block', marginTop: '0.25rem' }}>
          {helperText}
        </small>
      )}
      {errorMessage && (
        <span style={{ color: 'red', fontSize: '0.85rem', display: 'block' }}>
          {errorMessage}
        </span>
      )}
    </div>
  );
}
