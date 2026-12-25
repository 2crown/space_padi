
import { forwardRef, TextareaHTMLAttributes, useImperativeHandle, useRef } from "react";
import { get } from "react-hook-form";
import { cn } from "@/lib/utils";

interface CustomTextareaProps extends TextareaHTMLAttributes<HTMLTextAreaElement> {
    errors?: Record<string, unknown>;
    label: string;
    required?: boolean;
    labelStyle?: string;
    textStyle?:string
}

const CustomTextarea = forwardRef<HTMLTextAreaElement, CustomTextareaProps>(
    ({ className="", errors, name, label, labelStyle="", textStyle="", required, ...props }, ref) => {
        
        const inputRef = useRef<HTMLTextAreaElement>(null)

        useImperativeHandle(ref, () => inputRef.current!)
        const hasError = get(errors ?? {}, name)

        return (
            <div>
                <div className={`${className} custom-input-container`}>
                    <textarea
                        placeholder=" "
                        name={name}
                        className={cn(
                            `custom-input ${textStyle}`,
                            {
                                "custom-input-error": hasError,
                            }
                        )}
                        ref={inputRef}
                        {...props}
                    />

                    <label
                        htmlFor={name}
                        onClick={() => inputRef.current?.focus()}
                        className={cn(
                            `input-label ${labelStyle}`,
                            {
                                "input-error": hasError,
                            }
                        )}>
                        {label}
                        {required && <span className="required">*</span>}
                    </label>
                </div>

            </div>

        )
    }
)
CustomTextarea.displayName = "CustomTextarea"

export { CustomTextarea }
