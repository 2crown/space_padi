"use client";
import { zodResolver } from "@hookform/resolvers/zod";
import { SubmitHandler, useForm } from "react-hook-form";
import { z } from "zod";
import {
  Form,
  FormItem,
  FormControl,
  FormDescription,
  FormMessage,
  FormField,
} from "@/components/ui/form";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { CustomInput } from "../partial/CustomInput";
import { CustomTextarea } from "../partial/CustomTextarea";
import { useCreateGuestMessageMutation } from "@/lib/store/guets_message";

import guestMessageSchema from "@/lib/utility/form_schemas/guestMessageSchema";
import getErrorMessage from "@/lib/utility/form_error_handler";
import SectionWrapper from "../partial/SectionWrapper";
import SectionHeading from "../partial/SectionHeading";
import Alert from "@/lib/utility/alert";

type MessageValues = z.infer<typeof guestMessageSchema>;

const MessageForm = () => {
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const [createGuestMessage, { isLoading }] = useCreateGuestMessageMutation();

  const form = useForm<MessageValues>({
    resolver: zodResolver(guestMessageSchema),
    defaultValues: {
      guest_name: "",
      guest_email: "",
      guest_message: "",
    },
  });

  const onSubmit: SubmitHandler<MessageValues> = async (messageData) => {
    setErrorMessage(null);
    try {
      const res = await createGuestMessage({
        guest_name: messageData.guest_name,
        guest_email: messageData.guest_email,
        guest_message: messageData.guest_message,
      }).unwrap();

      if (process.env.STAGE && process.env.STAGE === "development") {
        console.log({ res });
      }
    } catch (error: unknown) {
      setErrorMessage(getErrorMessage(error));
    }
  };

  return (
    <SectionWrapper className="w-full h-full flex flex-col gap-4 bg-[rgba(6,6,96)] p-4 md:p-8">
      <SectionHeading className="text-white/80" text="Leave a Message" />
      <div className="w-full flex justify-center">
        <Form {...form}>
          <form
            onSubmit={form.handleSubmit(onSubmit)}
            className="contact-form border p-4"
          >
            <FormDescription className="text-white/80 text-center">
              Drop your message.
            </FormDescription>
            <FormField
              control={form.control}
              name="guest_name"
              render={({ field }) => (
                <FormItem>
                  <FormControl>
                    <CustomInput
                      label="Full Name"
                      required={true}
                      type="text"
                      errors={errorMessage ? { message: errorMessage } : {}}
                      {...field}
                      labelStyle="text-gray-300"
                      inputStyle="text-gray-200"
        
                    />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            ></FormField>
            <FormField
              control={form.control}
              name="guest_email"
              render={({ field }) => (
                <FormItem>
                  <FormControl>
                    <CustomInput
                      label="Email"
                      required={true}
                      type="email"
                      errors={errorMessage ? { message: errorMessage } : {}}
                      {...field}
                      labelStyle="text-gray-300"
                      inputStyle="text-gray-200"
                    />
                  </FormControl>
                </FormItem>
              )}
            ></FormField>

            <FormField
              control={form.control}
              name="guest_message"
              render={({ field }) => (
                <FormItem>
                  <FormControl>
                    <CustomTextarea
                      className=""
                      errors={errorMessage ? { message: errorMessage } : {}}
                      label="Enter your message"
                      required={true}
                      {...field}
                      labelStyle="text-gray-300"
                      textStyle="text-gray-300"
                    />
                  </FormControl>
                </FormItem>
              )}
            ></FormField>
            <div className="w-full flex justify-center">
              <Button
                disabled={isLoading}
                className={`${isLoading ? "bg-orange-200" : "bg-orange-500"} hover:bg-orange-600 px-8 py-2`}
              >
                Send Message
              </Button>
            </div>
          </form>
        </Form>
      </div>
    </SectionWrapper>
  );
};

export default MessageForm;
