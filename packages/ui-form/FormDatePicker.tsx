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
    <div style={{ marginBottom: '1rem' }}>
      {label && <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{label}</label>}
      <Controller
        name={name}
        control={control}
        render={({ field }) => (
          <DatePicker
            selected={field.value}
            onChange={(date) => field.onChange(date)}
          />
        )}
      />
      {errorMessage && <span style={{ color: 'red', fontSize: '0.85rem', display: 'block' }}>{errorMessage}</span>}
    </div>
  );
}
