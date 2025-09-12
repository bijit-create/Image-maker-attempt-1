import React from "react";
import { render, screen } from "@testing-library/react";
import { normalizeSvg } from "../test-utils/normalizeSvg";

// Adjust the import path to your component:
import TranslationPreview from "../components/TranslationPreview";
// If your component is `TranslationInterface.tsx`, import that instead.

describe("TranslationPreview SVG snapshot", () => {
  it("renders translated SVG identical in geometry to baseline", async () => {
    // Minimal props — adapt to your component API
    const originalSvg = `
      <svg viewBox="0 0 100 100" width="100" height="100">
        <rect id="box" x="10" y="10" width="80" height="80" />
      </svg>`;
    const translatedSvg = `
      <svg viewBox="0 0 100 100" width="100" height="100">
        <rect id="box" x="10" y="10" width="80" height="80" />
        <!-- text layers may differ but geometry must not -->
      </svg>`;

    const { container } = render(
      <TranslationPreview
        originalSvg={originalSvg}
        translatedSvg={translatedSvg}
        showDiff={true}
      />
    );

    // Snapshot the DOM subtree that contains the SVG
    const svgEl = container.querySelector("svg");
    expect(svgEl).toBeInTheDocument();

    const normalized = normalizeSvg(svgEl!.outerHTML);
    expect(normalized).toMatchSnapshot();
  });
});
