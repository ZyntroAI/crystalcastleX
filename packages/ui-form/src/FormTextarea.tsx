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
    <div className="mb-4">
      {label && <label className="block font-semibold mb-1">{label}</label>}
      <textarea
        {...register(name)}
        {...rest}
        className={`w-full px-2 py-2 rounded border min-h-[80px] ${errorMessage ? 'border-red-500' : 'border-gray-300'}`}
      />
      {errorMessage && <span className="block mt-1 text-red-500 text-sm">{errorMessage}</span>}
    </div>
  );
}
