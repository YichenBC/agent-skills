---
name: autonomous-gpu-rd
description: >-
  Orchestrate multi-hour autonomous GPU training, evaluation, and multi-track R&D
  over SSH without silent gaps. Use whenever running remote DDP training, multi-shard
  evaluations, H20/H200 staging, or iterative model improvement loops.
---

# Autonomous GPU R&D Workflow

## 1. Preflight Before Any Multi-GPU Launch
1. Verify target GPUs via `nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader`. Only claim `0 MiB` idle GPUs.
2. Run CPU contract tests + single-GPU memory/throughput smoke tests (with forward + backward + optimizer step matching real DDP batch size) before launching `torchrun`.
3. Confirm all required weights/caches (AlexNet, RAFT, checkpoints) exist locally or on NFS so rank-0 workers never stall waiting on network downloads.

## 2. Zero-Silent-Gap Execution Protocol
Immediately after launching a background remote PID (`setsid ... < /dev/null > log 2>&1 & echo PID:$!`):
1. Verify PID alive and GPU memory allocated (`ps -p <PID>` + `nvidia-smi`).
2. Attach an exit-watcher background command:
   ```bash
   ssh <host> 'tail --pid=<PID> -f /dev/null && echo "EXITED" && tail -n 30 <log>'
   ```
3. Maintain ONE active `schedule` Cron watchdog (e.g. `*/10 * * * *`, `MaxIterations=24`) for the duration of the campaign to catch stalls, OOMs, or completed milestones. Cancel the Cron via `manage_task(Action="kill")` once the final milestone finishes.
4. Send milestone notifications via Feishu/Lark using single quotes (`--text '...'`) so backticks are never executed by zsh.

## 3. Parallel Multi-Track R&D & Escalation
- Split independent engineering deliverables (infra prep scripts, next-gen architecture code, eval adapters) using `multibot` or subagents while existing training runs occupy GPUs.
- Keep `step 500` fast offline diagnostics enabled on a free single GPU to detect blurring, identity drift, or color lock failure early instead of waiting 2000 steps.
- Only promote a checkpoint after: (a) offline `(alpha_L, alpha_ab, alpha_glob)` Pareto sweep, (b) full OOD/closed-loop benchmark pass, and (c) direct visual inspection of stitched zoom sheets via `read_file`.
