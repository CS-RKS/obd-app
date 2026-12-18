# Guidance for coding agents and contributors

## Company baseline (mandatory)

This repository follows the **Creative Solutions Universal Master Prompt v1.1**:
[`docs/CS_MASTER_PROMPT.md`](docs/CS_MASTER_PROMPT.md). Read it in full before any work.

- It applies to every task in this repository, for humans and AI agents alike.
- Project-specific rules below may be stricter, never weaker.
- If a rule here conflicts with the master prompt on security, data integrity or safety,
  the stricter rule wins; stop and ask the owner if unclear.
- Communicate with the owner in Albanian; code, comments, commits, logs and technical docs in English.

## Project-specific rules

- Vehicle communication is read-only by default (master prompt section 16).
- Any write to a vehicle ECU (coding, adaptations, resets) needs explicit user confirmation that names the exact change and risk, a backup of the current value, and precondition checks (battery voltage, ignition, stable connection, supported model).
- Write and actuation commands are blocked in code while the vehicle is moving.
- Unknown or unsupported vehicle models stay read-only.
- This repository is public: never commit secrets, VINs, customer data or vendor-licensed material.
