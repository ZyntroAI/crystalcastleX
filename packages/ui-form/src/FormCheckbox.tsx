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
    <div className="mb-4">
      <label className="flex items-center gap-2">
        <input type="checkbox" {...register(name)} />
        {label}
      </label>
      {errorMessage && <span className="block mt-1 text-red-500 text-sm">{errorMessage}</span>}
    </div>
  );
}
