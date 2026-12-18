import { describe, it, expect } from "vitest";
import { greeting, getGreeting } from "../src/index";

describe("TypeScript smoke test", () => {
  it("should return correct greeting", () => {
    expect(greeting).toBe("Design Patterns in TypeScript");
    expect(getGreeting()).toBe("Design Patterns in TypeScript");
  });
});
