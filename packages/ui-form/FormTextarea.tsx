import React from 'react';
import { useFormContext, FieldPath, FieldValues } from 'react-hook-form';

interface FormTextareaProps<TFieldValues extends FieldValues>
  extends React.TextareaHTMLAttributes<HTMLTextAreaElement> {
  name: FieldPath<TFieldValues>;
  label?: string;
}

export function FormTextarea<TFieldValues extends FieldValues = FieldValues>({
  name,
  label,
  ...rest
}: FormTextareaProps<TFieldValues>) {
  const { register, formState: { errors } } = useFormContext<TFieldValues>();
  const errorMessage = errors[name]?.message as string | undefined;

  return (
    <div style={{ marginBottom: '1rem' }}>
      {label && <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{label}</label>}
      <textarea
        {...register(name)}
        {...rest}
        style={{
          width: '100%',
          padding: '0.5rem',
          borderRadius: '4px',
          border: errorMessage ? '1px solid red' : '1px solid #ccc',
          minHeight: '80px'
        }}
      />
      {errorMessage && <span style={{ color: 'red', fontSize: '0.85rem' }}>{errorMessage}</span>}
    </div>
  );
}
