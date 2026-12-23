import { packager } from "@electron/packager";
import { copyFile, mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { execFileSync } from "node:child_process";

const targets = ["linux-x64", "win32-x64", "darwin-arm64", "darwin-x64"];
const requested = process.argv.slice(2);
const dir = await mkdtemp(join(tmpdir(), "party-street-"));
try {
  // Use only the standalone release. Never bundle the development checkout.
  execFileSync("python3", ["-m", "zipfile", "-e", "../dist/Party Street.zip", dir]);
  await copyFile("main.cjs", join(dir, "main.cjs"));
  await copyFile("../assets/party-street/sheets/icon.png", join(dir, "icon.png"));
  await writeFile(join(dir, "package.json"), JSON.stringify({
    name: "party-street", productName: "Party Street", version: "1.0.0", main: "main.cjs",
  }));
  for (const target of requested.length ? requested : targets) {
    if (!targets.includes(target)) throw Error("Unsupported target " + target);
    const [platform, arch] = target.split("-");
    console.log("Building", target);
    const [path] = await packager({
      dir, platform, arch, electronVersion: "45.8.2",
      icon: resolve(platform === "darwin" ? "icon.icns" : "icon.ico"),
      name: "Party Street", appBundleId: "game.partystreet.desktop",
      out: resolve("../releases"), overwrite: true, prune: false,
    });
    if (platform === "darwin") {
      // Adding the game breaks the signature Electron ships with, and macOS then
      // calls the app damaged. Only a Mac can sign it again.
      if (process.platform === "darwin")
        execFileSync("codesign", ["--force", "--deep", "--sign", "-", join(path, "Party Street.app")], { stdio: "inherit" });
      else console.warn("WARNING: built without a Mac, so macOS will refuse to open this app. Use the GitHub release build.");
    }
    execFileSync("python3", ["archive.py", path], { stdio: "inherit" });
  }
} finally {
  await rm(dir, { recursive: true, force: true });
}
