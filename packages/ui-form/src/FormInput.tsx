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
    <div className="mb-4">
      {label && (
        <label className="block font-semibold mb-1">
          {label}
        </label>
      )}
      <input
        {...register(name, { valueAsNumber: type === 'number' })}
        {...rest}
        className={`w-full px-2 py-2 rounded border ${errorMessage ? 'border-red-500' : 'border-gray-300'}`}
      />
      {helperText && !errorMessage && (
        <small className="block mt-1 text-gray-600">
          {helperText}
        </small>
      )}
      {errorMessage && (
        <span className="block mt-1 text-red-500 text-sm">
          {errorMessage}
        </span>
      )}
    </div>
  );
}
