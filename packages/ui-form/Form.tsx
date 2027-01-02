import React from 'react';
import { UseFormReturn, FormProvider, FieldValues } from 'react-hook-form';

interface FormProps<TFieldValues extends FieldValues>
  extends Omit<React.FormHTMLAttributes<HTMLFormElement>, 'onSubmit'> {
  methods: UseFormReturn<TFieldValues>;
  onSubmit: (data: TFieldValues) => void | Promise<void>;
  children: React.ReactNode;
}

export function Form<TFieldValues extends FieldValues>({
  methods,
  onSubmit,
  children,
  ...rest
}: FormProps<TFieldValues>) {
  return (
    <FormProvider {...methods}>
      <form onSubmit={methods.handleSubmit(onSubmit)} {...rest}>
        {children}
      </form>
    </FormProvider>
  );
}
