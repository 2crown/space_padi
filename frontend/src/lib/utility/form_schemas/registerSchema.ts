import { z } from "zod";

const registerSchema = z.object({
  first_name: z.string().min(1, "First name is required."),
  middle_name: z.string(),
  last_name: z.string().min(1, "Last name is required."),
  email: z.email("Enter a valid email address.").min(1, "Email is required"),
  password: z.string().min(8, "Password must be at least 8 characters."),
  password_confirmation: z
    .string()
    .min(8, "Password confirmation must be at least 8 characters"),
});

export default registerSchema;
