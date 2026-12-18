import type { ApolloError } from "@apollo/client";

export function friendlyError(err: ApolloError): { text: string; requestId?: string } {
  if (err.networkError && err.graphQLErrors.length === 0) {
    return { text: "Cannot reach the server. Is the backend running (make up)?" };
  }
  const first = err.graphQLErrors[0];
  const code = first?.extensions?.code as string | undefined;
  const requestId = first?.extensions?.requestId as string | undefined;
  const text: Record<string, string> = {
    SERVICE_UNAVAILABLE: "A backend service is not available. Please try again in a moment.",
    BAD_USER_INPUT: first?.message ?? "Please check your input.",
    TIMEOUT: "The server took too long. Please try again.",
  };
  return { text: (code && text[code]) || "Something went wrong. Please try again.", requestId };
}