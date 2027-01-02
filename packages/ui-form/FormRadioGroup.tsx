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
    <div className="mb-4">
      {label && <label className="block font-semibold mb-2">{label}</label>}
      <div className="flex gap-4">
        {options.map((opt) => (
          <label key={opt.value} className="flex items-center gap-1">
            <input type="radio" value={opt.value} {...register(name)} />
            {opt.label}
          </label>
        ))}
      </div>
      {errorMessage && <span className="block mt-1 text-red-500 text-sm">{errorMessage}</span>}
    </div>
  );
}
