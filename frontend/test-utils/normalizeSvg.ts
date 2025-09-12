export function normalizeSvg(svg: string): string {
  // Strip volatile attrs and normalize whitespace/float precision.
  let s = svg
    .replace(/\s?data-[a-z0-9-]+="[^"]*"/gi, "")
    .replace(/\s?aria-[a-z0-9-]+="[^"]*"/gi, "")
    .replace(/\s?class="[^"]*"/gi, "")
    .replace(/\s?style="[^"]*"/gi, "");

  // Round floats to 6 decimals.
  s = s.replace(/-?\d+(\.\d+)?(e[+-]?\d+)?/gi, (m) => {
    const v = Number(m);
    if (!Number.isFinite(v)) return m;
    return String(Math.round(v * 1e6) / 1e6);
  });

  // Collapse whitespace deterministically.
  s = s.replace(/\s+/g, " ").trim();
  return s;
}
