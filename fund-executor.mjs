// Fund the executor wallet from the owner wallet (testnet only).
// Reads the owner key from .upoch/secrets.json, never prints it.
// Usage: node fund-executor.mjs <amountEth>
import fs from "node:fs";
import { createWalletClient, http, parseEther } from "viem";
import { privateKeyToAccount } from "viem/accounts";

const RPC = "https://rpc.testnet.chain.robinhood.com";
const EXECUTOR = "0x091dfa10f8b43ce5d4433d6c993e74131904e187";
const amount = process.argv[2] || "0.005";

const secrets = JSON.parse(fs.readFileSync(".upoch/secrets.json", "utf8"));
const account = privateKeyToAccount(secrets.ownerKey);
const client = createWalletClient({ account, transport: http(RPC) });

const hash = await client.sendTransaction({ to: EXECUTOR, value: parseEther(amount) });
console.log("FUND_TX:", hash);
console.log("from:", account.address, "to:", EXECUTOR, "amount:", amount, "ETH (testnet)");
