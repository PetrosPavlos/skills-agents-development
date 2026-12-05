import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import App from "./App";

describe("App", () => {
  it("shows accessible PDF question-and-answer guidance", () => {
    render(<App />);

    expect(
      screen.getByRole("heading", { level: 1, name: /ask your pdf/i }),
    ).toBeInTheDocument();
    expect(screen.getByText(/upload a text-based pdf to get started/i))
      .toBeInTheDocument();
  });
});
