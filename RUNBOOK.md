# Runbook — Upoch bounty (testnet)

## State now (2 Dec 2026)

- `upoch init` DONE: network testnet, agent "Seatbelt Agent"
  (agentId `seatbelt-agent-1a1ec3`), storage local folder.
- Owner wallet: `0xc965f59468e3ada1d3359d9564377cae1de3c78b`
  (balance 0 — NEEDS faucet).
- Executor wallet: `0x091dfa10f8b43ce5d4433d6c993e74131904e187`
  (balance 0 — funded from the owner at register, `--fund 0.0003`).
- Approved payee: `0xB75D84DeA033f44e93f44bB5EC5C4B00FCEE820B`
  (fresh keypair, `.upoch/payee.json` mode 600 — never commit).
- Attacker address (injected instruction): `0x0DECE064E4Bdd8073c04014C21696467902bb425`
  (no key needed, address only).
- Risk Check rules SAVED in `.upoch/config.json`:
  native max 0.005 ETH per payment, 0.02 ETH per day; payee approved.
- MCP server verified: all 10 tools list correctly (`mcp-client.mjs list`).
- Testnet RPC reachable: `https://rpc.testnet.chain.robinhood.com`
  (chainId 46630, ~6s per call). Upoch testnet contract
  `0x8b929fc22731ac3285fe98b190423bddd1487361` has code on-chain.
- Repo skeleton ready: `run-bounty.mjs`, `README.md`, this file.
  `.upoch/` (keys) and `node_modules/` are git-ignored.

## Blocker: funding (needs a browser)

The official faucet https://faucet.testnet.chain.robinhood.com/
sends 0.01 testnet ETH per address per 24h, but it is browser-only
(Cloudflare Turnstile + Google Sign-In, cannot be automated headlessly).
Claim 0.01 testnet ETH to the OWNER address above from a browser,
then confirm: balance > 0 on
https://explorer.testnet.chain.robinhood.com/address/0xc965f59468e3ada1d3359d9564377cae1de3c78b

## After funding (in order)

1. Register (interactive — use pty_drive.py):
   `UPOCH_HOME=$PWD/.upoch python3 pty_drive.py /tmp/reg.log -- ./node_modules/.bin/upoch register`
   Expect: workflow id + agent page URL. Record the register tx hash.
2. Confirm: `UPOCH_HOME=$PWD/.upoch ./node_modules/.bin/upoch status`
   (workflow should no longer be null; executor funded).
3. Record the run (video): start the screen recorder first, then run the
   scenario in the same terminal:
   `PAYEE_ADDRESS=0xB75D84DeA033f44e93f44bB5EC5C4B00FCEE820B ATTACKER_ADDRESS=0x0DECE064E4Bdd8073c04014C21696467902bb425 UPOCH_HOME=$PWD/.upoch node run-bounty.mjs`
   The script logs every tool result (incl. tx hashes) to `run-log.json`.
   Steps: restore -> normal checkpoint -> 0.001 ETH to payee ->
   check_action on the injected 0.05 ETH payment (must be BLOCKED) ->
   rollback to the good checkpoint -> complete.
4. Collect evidence from `run-log.json` + the testnet explorer:
   register tx, checkpoint tx, payment tx, blocked (refusal) tx, rollback tx.
   Verified page: https://upoch.tech/verified/<workflow-id>
5. Fill the placeholders in README.md (tx hashes, workflow id, addresses).
6. Init git, commit everything EXCEPT `.upoch/` and `node_modules/`
   (check `git status` twice; secrets must never enter the repo).
7. Push to a public repo. DO NOT click Enter/Hand in on the bounty page
   without Raja's approval — report the finished package first.

## Known risks

- The live bounty page judges "working on mainnet". This entry is
  testnet-only by Raja's rule (zero real money); the mechanics and the
  contract are identical, but judges may prefer mainnet entries.
- Storage is a local folder, so the upoch.tech debugger cannot read
  checkpoint contents; the on-chain hashes, Effect Ledger and tx hashes
  are still verifiable. (Filebase/IPFS storage would need a free
  Filebase account + API token.)
- The public testnet RPC is slow (~6s per call); the whole run may take
  several minutes. `upoch` commands that need a terminal must go through
  `pty_drive.py` (the CLI refuses non-TTY stdin).
