import { z } from "zod";

/** A tool the model chose to call, and what it returned. */
export const ToolCall = z.object({
  name: z.string(),
  args: z.record(z.string(), z.unknown()),
  output: z.string(),
});
export type ToolCall = z.infer<typeof ToolCall>;

/** POST /chat response (main.py ChatResponse). */
export const ChatResponse = z.object({
  reply: z.string(),
  tool_calls: z.array(ToolCall),
});
export type ChatResponse = z.infer<typeof ChatResponse>;
