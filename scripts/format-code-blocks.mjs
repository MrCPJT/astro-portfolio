/**
 * Keeps code blocks in src/content to one format.
 *
 *   node scripts/format-code-blocks.mjs           check, exit 1 on any fault
 *   node scripts/format-code-blocks.mjs --write   reformat Python blocks
 *
 * Python blocks must match `ruff format` at 80 columns. No line in any block
 * may pass 80 columns, which is what the reading column fits without a
 * scrollbar. Ruff leaves long comments and docstrings alone, so fix those by
 * hand.
 */

import { execFileSync } from "node:child_process";
import { readFileSync, readdirSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const WIDTH = 80;
const ROOT = "src/content";
const FENCE = /^```(\w+)\n([\s\S]*?)^```$/gm;

const write = process.argv.includes("--write");

const ruff = (code) =>
  execFileSync(
    "uvx",
    [
      "ruff",
      "format",
      "--line-length",
      String(WIDTH),
      "--stdin-filename",
      "block.py",
    ],
    { input: code, encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] },
  );

const files = readdirSync(ROOT, { recursive: true })
  .filter((name) => /\.mdx?$/.test(name))
  .map((name) => join(ROOT, name));

const faults = [];

for (const file of files) {
  const source = readFileSync(file, "utf8");

  const result = source.replace(FENCE, (block, language, code, offset) => {
    const line = source.slice(0, offset).split("\n").length;
    let formatted = code;

    if (language === "python") {
      try {
        formatted = ruff(code);
      } catch (error) {
        faults.push(`${file}:${line} ruff could not parse the block`);
        return block;
      }

      if (formatted !== code && !write) {
        faults.push(`${file}:${line} Python block is not ruff-formatted`);
      }
    }

    const checked = write ? formatted : code;

    checked.split("\n").forEach((text, index) => {
      if (text.length > WIDTH) {
        faults.push(
          `${file}:${line + 1 + index} line is ${text.length} columns, over ${WIDTH}`,
        );
      }
    });

    return write ? `\`\`\`${language}\n${formatted}\`\`\`` : block;
  });

  if (write && result !== source) {
    writeFileSync(file, result);
    console.log(`formatted ${file}`);
  }
}

if (faults.length > 0) {
  console.error(faults.join("\n"));
  process.exit(1);
}

console.log(`Code blocks in ${files.length} files are consistent.`);
