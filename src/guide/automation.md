# Scripts, editors and scheduled work

- `bloodtype -p "question"` prints the final answer and exits. Piped input and `@file` arguments are included.
- `bloodtype --mode json` streams events as JSON lines; it exits with 1 if the run ends in an error or without an answer, also after writing every event. `--mode rpc` accepts commands on stdin (see `bloodtype --help` for the list). `bloodtype --describe` prints the full schema.
- `bloodtype acp` lets an editor or another harness drive BloodType over the Agent Client Protocol.
- `bloodtype mcp serve` exposes BloodType itself as an MCP server (`--read-only` limits it).
- Background commands end with the process that started them, including after `-p`, `--mode json`, a cron run or `bloodtype mcp serve`; stderr names the ones that were stopped.
- `bloodtype classify` runs fast yes/no questions in batch.
- `bloodtype cron` runs scheduled headless jobs and `bloodtype trigger` starts runs from other apps' requests (see `bloodtype guide schedule`).
- Inside a session: `/goal` keeps working until a goal is verified, `/loop` and the `cron_*` tools schedule repeated work, and `todo` keeps a checklist.

Run many agents by starting many `bloodtype --mode rpc` processes; each idle process is small.
