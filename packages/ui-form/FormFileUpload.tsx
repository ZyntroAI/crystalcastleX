import React from 'react';
import { Controller, useFormContext, FieldPath, FieldValues } from 'react-hook-form';

interface FormFileUploadProps<TFieldValues extends FieldValues> {
  name: FieldPath<TFieldValues>;
  label?: string;
  accept?: string;
}

export function FormFileUpload<TFieldValues extends FieldValues = FieldValues>({
  name,
  label,
  accept
}: FormFileUploadProps<TFieldValues>) {
  const { control, formState: { errors } } = useFormContext<TFieldValues>();
  const errorMessage = errors[name]?.message as string | undefined;

  return (
    <div style={{ marginBottom: '1rem' }}>
      {label && <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{label}</label>}
      <Controller
        name={name}
        control={control}
        render={({ field }) => (
          <input
            type="file"
            accept={accept}
            onChange={(e) => field.onChange(e.target.files?.[0])}
          />
        )}
      />
      {errorMessage && <span style={{ color: 'red', fontSize: '0.85rem', display: 'block' }}>{errorMessage}</span>}
    </div>
  );
}
