---
name: timp
description: Operate TIMP (TEE Inference Marketplace Protocol) from BloodType — explain confidential H200 hardware attestation, set up private models (/private-setup), inspect wallet & channel balances (/timp), verify cryptographic Intel TDX + TLS SPKI + EIP-712 receipts (/proof), and set limits or reclaim/withdraw USDC.
---

# TIMP (TEE Inference Marketplace Protocol) Skill

Use this skill whenever the user asks how TIMP works, asks whether their session is running inside a confidential GPU enclave, or wants to set up, inspect, fund, verify, limit, or withdraw USDC.

## How This Session Works
When BloodType uses the `bloodtype` / `timp` provider, prompts are routed through a local verifying TIMP proxy on the user's computer (started and stopped automatically by BloodType) to a hardware-attested confidential GPU enclave (**Intel TDX + NVIDIA H200 Confidential Computing**):
1. **Hardware & TLS Pinning:** Before sending prompts, the local proxy verifies the enclave's Intel TDX v4 DCAP quote against Intel PCS, checks pinned `MRTD`/`RTMR0–3` measurements against BloodType's bundled Base mainnet policy, appraises raw NVIDIA H200 CC evidence locally via `nvattest`, and pins the enclave's TLS SPKI public key (L4 TLS passthrough — cloud gateways and host operators cannot decrypt prompts or completions).
2. **Model Identity:** The enclave hashes and verifies loaded model weights and config against a cryptographic model manifest (`Jaython/Qwen4-35B-A3B-FP8-Uncensored`) before serving.
3. **Micropayments & Receipts (Base Mainnet `8453`):** Usage is settled via off-chain EIP-712 vouchers over Base mainnet's `DeliveryChannel` (`0xb93dd3c9570d60fa8cf316b9cdf8a73430aba7d2`), discovered via `ProviderMarket` (`0x15753349264a3b813348ce38493f13859ab264f4`) and checked against `SoftwareBlocklist` (`0xa564b3c4ececb4b6500c1560e088c60509b750ad`). Every reply prints exact USDC cost, job ID, and channel ID inline.
4. **Honest Trust Boundary:** Confidential hardware removes trust in the host/cloud operator, not in Intel/NVIDIA silicon or measured open-source enclave code. Metadata (timing, token counts, ciphertext lengths, on-chain channel funding) is outside TEE guarantees.

## Built-in Slash Commands & CLI Tools
- **`/private-setup`**: Guided in-app setup (installs `timp` + `nvattest`, creates/migrates local `0600` Base wallet, shows QR, polls for USDC + ETH, activates private model).
- **`/proof`**: Shows the hardware verification verdict (`verified_dcap_v4`), pinned MRTD/RTMR3/TLS SPKI, active channel balance, and latest enclave-signed receipt.
- **`/timp status`**: Shows network, contract, local wallet address, ETH/USDC balances, verifier & proxy health.
- **`/timp add`**: Displays the Base funding address and QR code.
- **`/timp limit <usd>`**: Sets deposit & daily spending limits in USD.
- **`/timp reclaim`** / **`/timp withdraw <0xDestination>`**: Reclaims expired channels and previews/executes withdrawing free USDC (ETH stays for gas; active channel deposits unlock after ~2h).
- **CLI equivalents:** `bloodtype timp setup | status | proof | add | limit | reclaim | withdraw`.

## Security Rules (ALWAYS FOLLOW)
1. **NEVER** print, log, or pass `~/.bloodtype/timp/wallet.key` contents to stdout or CLI arguments.
2. **NEVER** pass `Authorization: Bearer ...` tokens on a `curl` command line (`-H`); pass them via stdin (`curl -sS -K -`) so they do not appear in `ps`.
3. **NEVER** disable attestation verification (`--allow-unverified-dev-attestation`) against the live H200 enclave.
