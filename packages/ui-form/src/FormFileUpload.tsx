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
    <div className="mb-4">
      {label && <label className="block font-semibold mb-1">{label}</label>}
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
      {errorMessage && <span className="block mt-1 text-red-500 text-sm">{errorMessage}</span>}
    </div>
  );
}
