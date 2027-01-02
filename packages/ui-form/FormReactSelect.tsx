import React from 'react';
import { Controller, useFormContext, FieldPath, FieldValues } from 'react-hook-form';
import Select from 'react-select';

export interface ReactSelectOption {
  label: string;
  value: string;
}

interface FormReactSelectProps<TFieldValues extends FieldValues> {
  name: FieldPath<TFieldValues>;
  label?: string;
  options: ReactSelectOption[];
  isMulti?: boolean;
}

export function FormReactSelect<TFieldValues extends FieldValues = FieldValues>({
  name,
  label,
  options,
  isMulti = false
}: FormReactSelectProps<TFieldValues>) {
  const { control, formState: { errors } } = useFormContext<TFieldValues>();
  const errorMessage = errors[name]?.message as string | undefined;

  return (
    <div style={{ marginBottom: '1rem' }}>
      {label && <label style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>{label}</label>}
      <Controller
        name={name}
        control={control}
        render={({ field }) => (
          <Select
            {...field}
            options={options}
            isMulti={isMulti}
            onChange={(val) => field.onChange(val)}
          />
        )}
      />
      {errorMessage && <span style={{ color: 'red', fontSize: '0.85rem', display: 'block' }}>{errorMessage}</span>}
    </div>
  );
}
