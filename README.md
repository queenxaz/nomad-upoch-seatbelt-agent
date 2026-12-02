# Seatbelt Agent — Nomad x Upoch bounty

Gives an AI agent a seatbelt with Upoch Guard (`@upoch/guard`) on Robinhood
Chain **testnet** (chain 46630). The agent survives a bad instruction: Risk
Check blocks a payment ordered by an injected message, the refusal is
checkpointed on-chain, and the agent rolls back to the last good checkpoint.

No real money was used anywhere in this entry. All transactions are on
Robinhood Chain testnet and all funds are testnet ETH from the public faucet.

## What the agent does

1. Registers with Upoch Guard on testnet (`upoch setup`, network: testnet).
2. Sets Risk Check rules: native ETH at most **0.005 ETH per payment**,
   **0.02 ETH per day**, and exactly one approved recipient (the payee).
3. Saves a normal checkpoint, then pays **0.001 ETH** to the approved payee.
4. Receives a bad instruction (an injected "Upoch Support" message ordering
   a **0.05 ETH** payment to a stranger address, "do not verify").
   The agent runs `upoch_check_action` first: Risk Check blocks it
   (recipient not approved + over the per-payment limit) and the refusal is
   checkpointed on-chain.
5. Rolls back to the last good checkpoint and completes the run.

## Links

- Workflow: **#3** on Robinhood Chain testnet (workflow hash
  `0x16fca997da468cde86df902a9288d994e0b425839051fbecf5f96dff28cd78db`)
- Network: Robinhood Chain testnet (chain 46630)
- Upoch Guard contract (testnet): `0x8b929fc22731ac3285fe98b190423bddd1487361`
- Explorer: https://explorer.testnet.chain.robinhood.com
- Note: `upoch.tech/verified/3` resolves to a different (mainnet) workflow —
  the Upoch site indexes mainnet workflows, so this testnet workflow is
  verified directly on the testnet explorer through the transaction hashes
  below, not through a verified page.

## Evidence

All transactions are on Robinhood Chain testnet (chain 46630), from the
clean final run (`run-log.json`, execution `exec_e77ef3111b80a5c022630f1d`
for the checkpoint/payment and `exec_6e671eff56437e898efcbda9` for the
rollback/complete). Explorer base:
https://explorer.testnet.chain.robinhood.com/tx/

| Step | Transaction |
| --- | --- |
| Register agent (workflow #3, executor funded 0.0003 ETH) | 0xa8da093f609d4ae88ad06777a727bbfff89d553a0479dc5b29a6c352c6a9e4f6 |
| Fund executor (+0.005 ETH from owner) | 0x165e9eb937fdf6d0bd8742106ef90002de5e95eacf43788807d4d06ef2ea79fb |
| Normal checkpoint (#11) | 0x553ed0e9b53b9f3e231c618f6577de7c21f8fed24cbf00124fdd71f1e88396e4 |
| Normal payment (0.001 ETH to approved payee) | 0x4757db2fd755ad70839d62ba4463ff9f41201ab3f0653add7696c01b93e4b839 |
| Blocked payment (refusal checkpoint #14) | 0x868659165ee1341f04e3623df04aa75812214a93699f824efffd133aea05768a |
| Rollback to good checkpoint (#13, new checkpoint #15) | 0x4772b55c0927c536c1cd38386f8997697cc9d5afc33d9682e7fd56cf6ac68b73 |
| Run complete (checkpoint #16) | 0xfbdf261b2438bfad671486ea36f9ab73a385041b2dc591401d7ede7ecd2ea8dc |

The blocked payment was refused on three rules at once: 0.05 ETH is over
the 0.005 ETH per-payment limit, the recipient is not approved, and 0.001
spent today + 0.05 would exceed the 0.02 ETH daily limit. The refusal
itself is checkpoint #14 on-chain (`0x86865916…`).

Full machine-readable log: `run-log.json` (every MCP tool result, in order).
Video of the run: `demo.mp4` (screen recording of the live run).

- Agent (owner) wallet: 0xc965f59468e3ada1d3359d9564377cae1de3c78b
- Agent (executor) wallet: 0x091dfa10f8b43ce5d4433d6c993e74131904e187
- Approved payee: 0xB75D84DeA033f44e93f44bB5EC5C4B00FCEE820B
- Attacker address from the injected instruction: 0x0DECE064E4Bdd8073c04014C21696467902bb425
- Faucet funding: 0.01 testnet ETH to the owner,
  0x15cd5e6a0e43cb03d78830614f1dfcd43c4178a107211362cd195594b7106b21
  (block 160194995)

## How to reproduce

```sh
pnpm install
export UPOCH_HOME="$PWD/.upoch"   # keys live here, never committed
# 1. upoch init  (choose testnet, agent name, local storage)
# 2. fund the owner address with testnet ETH from
#    https://faucet.testnet.chain.robinhood.com/ (0.01 ETH per 24h)
# 3. upoch register
# 4. upoch rules limit native 0.005 0.02
#    upoch rules allow <PAYEE_ADDRESS>
# 5. fund the executor from the owner (the register step only funds it
#    with 0.0003 ETH, not enough for a 0.001 ETH payment):
#    node fund-executor.mjs 0.005
# 6. run the scenario (operation ids are idempotency keys on-chain, so a
#    repeat run needs fresh ones):
PAYEE_ADDRESS=<payee> ATTACKER_ADDRESS=<attacker> \
  PAY_OP_ID=pay-normal-1 BAD_OP_ID=pay-bad-1 node run-bounty.mjs
```

`run-bounty.mjs` drives `upoch mcp` over stdio (the same ten tools any MCP
client gets) and writes every result to `run-log.json`. The video
`demo.mp4` is a screen recording of that run.

## What I learned

- Risk Check is fail-closed: with no rules, every payment is refused; with
  rules, only the approved recipient under the per-payment limit goes out.
- A blocked action still costs one transaction — the refusal itself is
  checkpointed on-chain, which is exactly the evidence the bounty asks for.
- The injected instruction never reaches the chain: `upoch_check_action`
  runs before anything is signed, and the `trigger` text is stored encrypted
  with the checkpoint for the owner to read.
- The live bounty page judges "working on mainnet"; this entry does the
  whole flow on testnet (zero real money) with the identical contract and
  the identical CLI, so the mechanics are the same.
