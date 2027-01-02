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
    <div className="mb-4">
      {label && <label className="block font-semibold mb-1">{label}</label>}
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
      {errorMessage && <span className="block mt-1 text-red-500 text-sm">{errorMessage}</span>}
    </div>
  );
}
