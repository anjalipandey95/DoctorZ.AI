import type { ButtonHTMLAttributes } from "react";
import { cn } from "../lib/utils";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "default" | "link";
}

export function Button({ className, variant = "default", ...props }: ButtonProps) {
  const styles =
    variant === "link"
      ? "text-blue-600 underline-offset-4 hover:underline p-0 h-auto"
      : "inline-flex items-center justify-center rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800 cursor-pointer";
  return <button className={cn(styles, className)} {...props} />;
}