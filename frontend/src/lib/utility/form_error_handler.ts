function getErrorMessage(error: unknown): string {
  if (typeof error !== "object" || error === null || !("data" in error)) {
    return error instanceof Error ? error.message : "The request failed.";
  }

  const { data } = error;
  if (typeof data === "string") {
    return data;
  }

  if (typeof data !== "object" || data === null || !("detail" in data)) {
    return "The request failed. Please try again.";
  }

  const { detail } = data;
  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    return detail
      .map((item) =>
        typeof item === "object" &&
        item !== null &&
        "msg" in item &&
        typeof item.msg === "string"
          ? item.msg
          : "Please check the submitted information.",
      )
      .join(" ");
  }
  if (
    typeof detail === "object" &&
    detail !== null &&
    "message" in detail &&
    typeof detail.message === "string"
  ) {
    return detail.message;
  }

  return "The request failed. Please try again.";
}


export default getErrorMessage;