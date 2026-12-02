// Minimal MCP client over stdio for `upoch mcp`.
// Usage: node mcp-client.mjs <tool> '<json-args>'  (e.g. upoch_status '{}')
//   or: node mcp-client.mjs list
// Env: UPOCH_HOME must point at the bounty home.
import { spawn } from "node:child_process";

const UPOCH_BIN = new URL("./node_modules/.bin/upoch", import.meta.url).pathname;

const child = spawn(UPOCH_BIN, ["mcp"], {
  env: { ...process.env },
  stdio: ["pipe", "pipe", "pipe"],
});

let buf = "";
let nextId = 1;
const pending = new Map();
const notifications = [];
child.stdout.setEncoding("utf8");
child.stdout.on("data", (d) => {
  buf += d;
  let i;
  while ((i = buf.indexOf("\n")) >= 0) {
    const line = buf.slice(0, i).trim();
    buf = buf.slice(i + 1);
    if (!line) continue;
    let msg;
    try {
      msg = JSON.parse(line);
    } catch {
      continue;
    }
    if (msg.id !== undefined && pending.has(msg.id)) {
      const { resolve } = pending.get(msg.id);
      pending.delete(msg.id);
      resolve(msg);
    } else if (msg.method) {
      notifications.push(msg);
    }
  }
});
child.stderr.setEncoding("utf8");
child.stderr.on("data", (d) => process.stderr.write("[mcp-stderr] " + d));

function send(method, params) {
  const id = nextId++;
  return new Promise((resolve) => {
    pending.set(id, { resolve });
    child.stdin.write(JSON.stringify({ jsonrpc: "2.0", id, method, params }) + "\n");
  });
}
function notify(method, params) {
  child.stdin.write(JSON.stringify({ jsonrpc: "2.0", method, params }) + "\n");
}
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const init = await send("initialize", {
  protocolVersion: "2024-11-05",
  capabilities: {},
  clientInfo: { name: "seatbelt-driver", version: "0.1.0" },
});
if (init.error) {
  console.error("initialize failed:", JSON.stringify(init.error));
  process.exit(1);
}
notify("notifications/initialized", {});

const [cmd, argRaw] = process.argv.slice(2);
if (cmd === "list") {
  const res = await send("tools/list", {});
  console.log(JSON.stringify(res.result ?? res, null, 2));
} else {
  const args = argRaw ? JSON.parse(argRaw) : {};
  const res = await send("tools/call", { name: cmd, arguments: args });
  console.log(JSON.stringify(res.result ?? res, null, 2));
}
child.kill();
process.exit(0);
