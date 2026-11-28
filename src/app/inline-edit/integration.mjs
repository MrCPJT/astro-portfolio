/**
 * Inline editing for `astro dev`. Injects the editor overlay into every page
 * and serves the endpoints that write edits back to files in src/content
 * and keep the site comment queue.
 * Builds are untouched.
 */

import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  EditError,
  findBlock,
  readField,
  writeBlock,
  writeField,
} from "./source.mjs";
import {
  addComment,
  deleteComment,
  loadComments,
  replyToComment,
} from "./comments.mjs";

const ROUTE = "/__inline-edit";
const EDITABLE = /\.(md|ya?ml)$/;

function resolveContentFile(root, file) {
  const contentDir = path.join(root, "src/content");
  const abs = path.resolve(root, String(file ?? ""));
  if (!abs.startsWith(contentDir + path.sep) || !EDITABLE.test(abs)) {
    throw new EditError(403, `${file} is not an editable content file`);
  }
  return abs;
}

async function readJson(req) {
  let body = "";
  for await (const chunk of req) body += chunk;
  return JSON.parse(body);
}

function handler(root) {
  return async (req, res) => {
    const send = (status, data) => {
      res.statusCode = status;
      res.setHeader("Content-Type", "application/json");
      res.end(JSON.stringify(data));
    };

    try {
      // The custom header forces a CORS preflight, which this route never
      // answers, so other sites can't post edits to the dev server.

      if (req.method !== "POST" || req.headers["x-inline-edit"] !== "1") {
        throw new EditError(403, "Forbidden");
      }

      const body = await readJson(req);
      const route = new URL(req.url, "http://localhost").pathname;

      switch (route) {
        case "/comments/list": {
          const comments = await loadComments(root);
          return send(
            200,
            comments.filter((c) => c.page === body.page),
          );
        }
        case "/comments/add":
          return send(200, await addComment(root, body));

        case "/comments/reply":
          return send(
            200,
            await replyToComment(root, body.id, "you", body.text, "open"),
          );

        case "/comments/delete":
          await deleteComment(root, body.id);
          return send(200, { ok: true });
      }

      const abs = resolveContentFile(root, body.file);
      const source = await fs.readFile(abs, "utf8");

      switch (route) {
        case "/field/read":
          return send(200, { value: readField(source, body.file, body.path) });

        case "/field/write":
          await fs.writeFile(
            abs,
            writeField(source, body.file, body.path, body.expected, body.value),
          );
          return send(200, { ok: true });

        case "/block/find":
          return send(200, findBlock(source, body.file, body.candidates));

        case "/block/write":
          await fs.writeFile(
            abs,
            writeBlock(source, body.start, body.end, body.expected, body.text),
          );
          return send(200, { ok: true });

        default:
          throw new EditError(404, `No route ${route}`);
      }
    } catch (error) {
      send(error.status ?? 500, { error: error.message });
    }
  };
}

export default function inlineEdit() {
  let root;

  return {
    name: "inline-edit",
    hooks: {
      "astro:config:setup": ({ command, config, injectScript }) => {
        if (command !== "dev") return;
        root = fileURLToPath(config.root);
        injectScript("page", `import "/src/app/inline-edit/client.ts";`);
      },
      "astro:server:setup": ({ server }) => {
        server.middlewares.use(ROUTE, handler(root));
      },
    },
  };
}
