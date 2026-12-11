import { z } from "zod";

export const onboardingSteps = [
  "personal_address",
  "lifestyle_additional",
  "living_preferences",
  "social_preferences",
  "financial_information",
  "student_details",
] as const;

export type OnboardingStepId = (typeof onboardingSteps)[number];

const enumWithEmpty = <const T extends readonly [string, ...string[]]>(
  values: T,
) => z.union([z.enum(values), z.literal("")]).optional();

export const onboardingFormSchema = z.object({
    telephone: z.string().max(50).optional(),
    DOB: z.iso.date().or(z.literal("")).optional(),
    street: z.string().max(225).optional(),
    city: z.string().max(225).optional(),
    state_id: z.number().int().positive().optional(),
    lga_id: z.number().int().positive().optional(),
    is_primary: z.boolean().optional(),
    cooking_habit: enumWithEmpty([
      "rarely cook",
      "occasionally cook",
      "cook regularly",
    ]),
    smoking_habit: enumWithEmpty([
      "non-smoker",
      "occasional smoker",
      "regular smoker",
    ]),
    pet_ownership: enumWithEmpty([
      "no pets",
      "have pets",
      "prefer no pets",
      "open to pets",
    ]),
    typical_sleep_schedule: enumWithEmpty([
      "early riser",
      "night owl",
      "flexible",
    ]),
    cleanliness_level: enumWithEmpty([
      "very messy",
      "messy",
      "average",
      "clean",
      "very clean",
    ]),
    guest_policy: enumWithEmpty([
      "no guests",
      "occasional guests",
      "frequent guests",
    ]),
    noise_tolerance: enumWithEmpty([
      "very quiet",
      "moderate noise",
      "noisy environment",
    ]),
    work_from_home_frequency: enumWithEmpty([
      "never",
      "occasionally",
      "ocassionally",
      "occassionally",
      "frequently",
      "always",
    ]),
    study_from_home_frequency: enumWithEmpty([
      "never",
      "occasionally",
      "ocassionally",
      "occassionally",
      "frequently",
      "always",
    ]),
    work_schedule: enumWithEmpty(["remote", "hybrid", "office"]),
    age_range_of_preferred_co_renters: enumWithEmpty([
      "18-25",
      "26-35",
      "36-45",
      "46+",
    ]),
    utility_sharing_preferences: enumWithEmpty([
      "split equally",
      "based on usage",
      "included in rent",
    ]),
    preferred_gender_of_co_renters: enumWithEmpty([
      "male",
      "female",
      "no preference",
    ]),
    shared_space_expectations: z.string().max(2000).optional(),
    preferred_location_or_neighbourhood: z.string().max(225).optional(),
    preferred_rent_payment_interval: enumWithEmpty([
      "monthly",
      "biannual",
      "annual",
    ]),
    required_furnished_state: enumWithEmpty([
      "furnished",
      "semi-furnished",
      "unfurnished",
    ]),
    preferred_number_of_co_renters: z.number().int().min(0).optional(),
    required_shared_bathroom: z.boolean().optional(),
    required_parking_lots: z.boolean().optional(),
    english_language_level: enumWithEmpty([
      "very fluent",
      "fluent",
      "poor",
      "very poor",
    ]),
    indigenous_language_spoken: z.string().max(225).optional(),
    can_speak_nigerian_pidgin_english: z.boolean().optional(),
    hobbies: z.string().max(225).optional(),
    social_media_profile_link: z.string().max(225).optional(),
    religious_preference: enumWithEmpty([
      "christianity",
      "islam",
      "taditional",
      "none",
      "other",
    ]),
    ethnic_group_preference: z.string().max(225).optional(),
    employment_status: enumWithEmpty([
      "student",
      "professional",
      "business owner",
      "civil servant",
      "unemployed",
      "others",
    ]),
    annual_rent_budget_range: enumWithEmpty([
      "below 100k",
      "between 100k - 200k",
      "between 200k - 300k",
      "between 300k - 400k",
      "between 400k - 500k",
      "above 500k",
    ]),
    institution_name: z.string().max(225).optional(),
    course_of_study: z.string().max(225).optional(),
    year_of_study: z.string().max(225).optional(),
  });

export type OnboardingFormValues = z.infer<typeof onboardingFormSchema>;

export interface OnboardingField {
  name: keyof OnboardingFormValues;
  label: string;
  type: "text" | "date" | "number" | "select" | "checkbox" | "textarea";
  required?: boolean;
  options?: { label: string; value: string }[];
  placeholder?: string;
}

const options = (values: string[]) =>
  values.map((value) => ({ label: value, value }));

export const onboardingFields: Record<OnboardingStepId, OnboardingField[]> = {
  personal_address: [
    { name: "telephone", label: "Phone number", type: "text", required: true },
    { name: "DOB", label: "Date of birth", type: "date", required: true },
    { name: "street", label: "Street address", type: "text", required: true },
    { name: "city", label: "City", type: "text", required: true },
    {
      name: "state_id",
      label: "State",
      type: "select",
      required: true,
      options: [],
    },
    {
      name: "lga_id",
      label: "Local government area",
      type: "select",
      required: true,
      options: [],
    },
    {
      name: "is_primary",
      label: "Use this as my primary address",
      type: "checkbox",
      required: true,
    },
  ],
  lifestyle_additional: [
    {
      name: "cooking_habit",
      label: "Cooking habits",
      type: "select",
      options: options(["rarely cook", "occasionally cook", "cook regularly"]),
    },
    {
      name: "smoking_habit",
      label: "Smoking",
      type: "select",
      required: true,
      options: options(["non-smoker", "occasional smoker", "regular smoker"]),
    },
    {
      name: "pet_ownership",
      label: "Pets",
      type: "select",
      required: true,
      options: options(["no pets", "have pets", "prefer no pets", "open to pets"]),
    },
    {
      name: "typical_sleep_schedule",
      label: "Sleep schedule",
      type: "select",
      required: true,
      options: options(["early riser", "night owl", "flexible"]),
    },
    {
      name: "cleanliness_level",
      label: "Cleanliness",
      type: "select",
      required: true,
      options: options(["very messy", "messy", "average", "clean", "very clean"]),
    },
    {
      name: "guest_policy",
      label: "Guests",
      type: "select",
      required: true,
      options: options(["no guests", "occasional guests", "frequent guests"]),
    },
    {
      name: "noise_tolerance",
      label: "Noise tolerance",
      type: "select",
      required: true,
      options: options(["very quiet", "moderate noise", "noisy environment"]),
    },
    {
      name: "work_from_home_frequency",
      label: "Work from home frequency",
      type: "select",
      options: options(["never", "occasionally", "frequently", "always"]),
    },
    {
      name: "study_from_home_frequency",
      label: "Study from home frequency",
      type: "select",
      options: options(["never", "occasionally", "frequently", "always"]),
    },
    {
      name: "work_schedule",
      label: "Work schedule",
      type: "select",
      options: options(["remote", "hybrid", "office"]),
    },
    {
      name: "age_range_of_preferred_co_renters",
      label: "Preferred co-renter age",
      type: "select",
      required: true,
      options: options(["18-25", "26-35", "36-45", "46+"]),
    },
    {
      name: "utility_sharing_preferences",
      label: "Utility sharing",
      type: "select",
      required: true,
      options: options(["split equally", "based on usage", "included in rent"]),
    },
    {
      name: "preferred_gender_of_co_renters",
      label: "Preferred co-renter gender",
      type: "select",
      required: true,
      options: options(["male", "female", "no preference"]),
    },
    {
      name: "shared_space_expectations",
      label: "Shared-space expectations",
      type: "textarea",
      placeholder: "Anything you'd like housemates to know?",
    },
  ],
  living_preferences: [
    {
      name: "preferred_location_or_neighbourhood",
      label: "Preferred neighbourhood",
      type: "text",
    },
    {
      name: "preferred_rent_payment_interval",
      label: "Rent payment interval",
      type: "select",
      required: true,
      options: options(["monthly", "biannual", "annual"]),
    },
    {
      name: "required_furnished_state",
      label: "Furnishing",
      type: "select",
      required: true,
      options: options(["furnished", "semi-furnished", "unfurnished"]),
    },
    {
      name: "preferred_number_of_co_renters",
      label: "Preferred number of co-renters",
      type: "number",
      required: true,
    },
    {
      name: "required_shared_bathroom",
      label: "A shared bathroom is acceptable",
      type: "checkbox",
      required: true,
    },
    {
      name: "required_parking_lots",
      label: "Parking is required",
      type: "checkbox",
      required: true,
    },
  ],
  social_preferences: [
    {
      name: "english_language_level",
      label: "English proficiency",
      type: "select",
      options: options(["very fluent", "fluent", "poor", "very poor"]),
    },
    {
      name: "indigenous_language_spoken",
      label: "Indigenous language spoken",
      type: "text",
    },
    {
      name: "can_speak_nigerian_pidgin_english",
      label: "I speak Nigerian Pidgin English",
      type: "checkbox",
    },
    { name: "hobbies", label: "Hobbies", type: "textarea", required: true },
    {
      name: "social_media_profile_link",
      label: "Social media profile link",
      type: "text",
      required: true,
    },
    {
      name: "religious_preference",
      label: "Religious preference",
      type: "select",
      options: [
        { label: "Christianity", value: "christianity" },
        { label: "Islam", value: "islam" },
        { label: "Traditional", value: "taditional" },
        { label: "None", value: "none" },
        { label: "Other", value: "other" },
      ],
    },
    {
      name: "ethnic_group_preference",
      label: "Ethnic group",
      type: "text",
      required: true,
    },
  ],
  financial_information: [
    {
      name: "employment_status",
      label: "Employment status",
      type: "select",
      required: true,
      options: options([
        "student",
        "professional",
        "business owner",
        "civil servant",
        "unemployed",
        "others",
      ]),
    },
    {
      name: "annual_rent_budget_range",
      label: "Annual rent budget",
      type: "select",
      required: true,
      options: options([
        "below 100k",
        "between 100k - 200k",
        "between 200k - 300k",
        "between 300k - 400k",
        "between 400k - 500k",
        "above 500k",
      ]),
    },
  ],
  student_details: [
    {
      name: "institution_name",
      label: "Institution",
      type: "text",
      required: true,
    },
    { name: "course_of_study", label: "Course of study", type: "text" },
    {
      name: "year_of_study",
      label: "Year of study",
      type: "text",
      required: true,
    },
  ],
};

export const onboardingStepTitles: Record<OnboardingStepId, string> = {
  personal_address: "Personal details & address",
  lifestyle_additional: "Lifestyle & housemate preferences",
  living_preferences: "Living preferences",
  social_preferences: "Social preferences",
  financial_information: "Employment & budget",
  student_details: "Student details",
};


export function getStepSchema(step: OnboardingStepId) {
  return onboardingFormSchema.superRefine((values, context) => {
    const required = onboardingFields[step]
      .filter((field) => field.required)
      .map((field) => field.name);
      
    for (const field of required) {
      const value = values[field];
      if (value === undefined || value === null || value === "") {
        context.addIssue({
          code: "custom",
          path: [field],
          message: "This field is required.",
        });
      }
    }
  });
}

export function getStepDefaults(
  step: OnboardingStepId,
): OnboardingFormValues {
  switch (step) {
    case "personal_address":
      return { is_primary: true };
    case "living_preferences":
      return {
        preferred_number_of_co_renters: 0,
        required_shared_bathroom: false,
        required_parking_lots: false,
      };
    case "social_preferences":
      return { can_speak_nigerian_pidgin_english: false };
    default:
      return {};
  }
}
