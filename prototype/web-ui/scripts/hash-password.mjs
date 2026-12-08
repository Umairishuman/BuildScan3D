// Makes the values the web login needs (docs/SECURITY.md §8). Reads the .ts file directly: Node 22.18+ as is;
// Node 22.6 - 22.17 needs `node --experimental-strip-types scripts/hash-password.mjs ...` (seen on 22.15.1, 2026-12-08).
//
//   node scripts/hash-password.mjs                  asks for a password (hidden), prints its hash
//   node scripts/hash-password.mjs --entry a@b.c admin    prints a ready AUTH_USERS entry
//   node scripts/hash-password.mjs --secret         prints a new random AUTH_SESSION_SECRET
//
// The password is read from the terminal, never from the command line (shell history, process list).
import { randomBytes } from "node:crypto";
import { hashPassword, MIN_NEW_PASSWORD_LENGTH, MAX_PASSWORD_LENGTH } from "../src/lib/auth/password.ts";

const args = process.argv.slice(2);

if (args.includes("--secret")) {
  console.log(randomBytes(48).toString("base64url"));
  process.exit(0);
}

function askHidden(prompt) {
  return new Promise((resolve, reject) => {
    if (!process.stdin.isTTY) {
      // piped input (scripts, tests): one line
      let buf = "";
      process.stdin.setEncoding("utf8");
      process.stdin.on("data", (d) => (buf += d));
      process.stdin.on("end", () => resolve(buf.split(/\r?\n/)[0]));
      process.stdin.on("error", reject);
      return;
    }
    process.stdout.write(prompt);
    process.stdin.setRawMode(true);
    process.stdin.resume();
    process.stdin.setEncoding("utf8");
    let value = "";
    const onData = (ch) => {
      for (const c of ch) {
        if (c === "\u0003") process.exit(130); // Ctrl-C
        if (c === "\r" || c === "\n") {
          process.stdin.setRawMode(false);
          process.stdin.pause();
          process.stdin.off("data", onData);
          process.stdout.write("\n");
          return resolve(value);
        }
        if (c === "\u007f" || c === "\b") value = value.slice(0, -1);
        else value += c;
      }
    };
    process.stdin.on("data", onData);
  });
}

const password = await askHidden("Password: ");
if (password.length < MIN_NEW_PASSWORD_LENGTH || password.length > MAX_PASSWORD_LENGTH) {
  console.error(`The password must be ${MIN_NEW_PASSWORD_LENGTH} to ${MAX_PASSWORD_LENGTH} characters.`);
  process.exit(1);
}
const hash = await hashPassword(password);

const i = args.indexOf("--entry");
if (i >= 0) {
  const [email, role] = [args[i + 1], args[i + 2]];
  if (!email || !/^[^\s:;@]+@[^\s:;@]+$/.test(email) || (role !== "admin" && role !== "viewer")) {
    console.error("Usage: --entry <e-mail> <admin|viewer>");
    process.exit(1);
  }
  console.log(`${email.toLowerCase()}:${role}:${hash}`);
} else {
  console.log(hash);
}
