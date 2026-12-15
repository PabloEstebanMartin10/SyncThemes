import { describe, it, vi, afterEach } from "vitest";
import { render, screen } from "@testing-library/react";
import App from "./App";

afterEach(() => {
  vi.unstubAllGlobals();
});

describe("App", () => {
  it("muestra ok cuando el backend responde bien", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn().mockResolvedValue({
        ok: true,
        status: 200,
        json: () => Promise.resolve({ status: "Ok" }),
      }),
    );
    render(<App />);

    await screen.findByText("Ok");
  });
});
