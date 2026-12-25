import {z} from "zod"
const guestMessageSchema = z.object({
  guest_name: z
    .string()
    .min(3, {
      message: "Name must be at least 3 characters.",
    })
    .trim(),

  guest_email: z
    .email()
    .min(1, {
      message: "Email is required.",
    })
    .trim(),

  guest_message: z.string().min(5, "Message is required"),
});

export default guestMessageSchema