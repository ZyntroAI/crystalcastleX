import React from 'react';
import { Controller, useFormContext, FieldPath, FieldValues } from 'react-hook-form';
import DatePicker from 'react-datepicker';
import 'react-datepicker/dist/react-datepicker.css';

interface FormDatePickerProps<TFieldValues extends FieldValues> {
  name: FieldPath<TFieldValues>;
  label?: string;
}

export function FormDatePicker<TFieldValues extends FieldValues = FieldValues>({
  name,
  label
}: FormDatePickerProps<TFieldValues>) {
  const { control, formState: { errors } } = useFormContext<TFieldValues>();
  const errorMessage = errors[name]?.message as string | undefined;

  return (
    <div className="mb-4">
      {label && <label className="block font-semibold mb-1">{label}</label>}
      <Controller
        name={name}
        control={control}
        render={({ field }) => (
          <DatePicker
            selected={field.value}
            onChange={(date) => field.onChange(date)}
            className="w-full px-2 py-2 rounded border border-gray-300"
          />
        )}
      />
      {errorMessage && <span className="block mt-1 text-red-500 text-sm">{errorMessage}</span>}
    </div>
  );
}
