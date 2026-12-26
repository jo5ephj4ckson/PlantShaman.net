// Build the deploy folder dist/ with only the public site files.
// Run: node tools/build_dist.mjs
import { cp, mkdir, readdir, rm, stat } from "node:fs/promises";
import { basename, dirname, extname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(dirname(fileURLToPath(import.meta.url)));
const dist = join(root, "dist");

const PUBLIC_DIRS = ["data", "assets/css", "assets/js", "assets/img"];
const PUBLIC_FILES = ["sitemap.xml", "robots.txt"];
// Build-only metadata, not needed by visitors.
const EXCLUDE = new Set(["image-sizes.json"]);

async function exists(path) {
  try {
    await stat(path);
    return true;
  } catch {
    return false;
  }
}

async function main() {
  await rm(dist, { recursive: true, force: true });
  await mkdir(dist, { recursive: true });

  for (const name of await readdir(root)) {
    if (extname(name) === ".html") {
      await cp(join(root, name), join(dist, name));
    }
  }
  for (const name of PUBLIC_FILES) {
    if (await exists(join(root, name))) {
      await cp(join(root, name), join(dist, name));
    }
  }
  for (const dir of PUBLIC_DIRS) {
    if (!(await exists(join(root, dir)))) continue;
    await cp(join(root, dir), join(dist, dir), {
      recursive: true,
      filter: (source) => !EXCLUDE.has(basename(source)),
    });
  }

  const all = await readdir(dist, { recursive: true, withFileTypes: true });
  let bytes = 0;
  let files = 0;
  for (const entry of all) {
    if (!entry.isFile()) continue;
    files += 1;
    bytes += (await stat(join(entry.parentPath, entry.name))).size;
  }
  console.log(`dist built: ${files} files, ${(bytes / 1024 / 1024).toFixed(2)} MB`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
