# Capstone Evidence Index

The canonical evidence folders are at the workspace root as `system1/` through `system4/`; those same four folders and `reflection-brief.md` are packaged at the ZIP root. Test logs preserve verbose pytest output, and run logs include command results and exit status.

- `system1/`: 29 passing tests. The live run is blocked because `ANTHROPIC_API_KEY` is unset; no summary or trace exists yet.
- `system2/`: restored solution installed successfully; 28 tests passed and 2 artifact-dependent tests skipped. The full run measured a 47,144-token baseline but stopped at case-fact extraction because neither API key nor authenticated Claude CLI was available; no budget or eval artifacts exist yet.
- `system3/`: 35 passing tests, validator `OK`, copied `CLAUDE.md` and `.claude/` tree.
- `system4/`: 33 passing tests, recorded Shift C run (17 of 40 defects), 980-byte hot state, and scratchpad.
- `environment.log`: Python and redacted API environment status, retained in the workspace evidence directory.

The reflection brief is deliberately marked incomplete where run-specific evidence could not be produced.
