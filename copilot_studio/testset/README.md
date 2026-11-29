# Test set

Harder test cases than the root `sample_*.txt` files, with contradictions, qualified opinions, carve-outs, expired and misfiled documents, a prompt injection and a multi-entity chain.

- `case_nordwind_chain/`: seven files to upload to the agent. Upload only these.
- `ANSWER_KEY_nordwind_chain.md`: expected results and how to score. Keep it away from the agent.

Use one new Copilot Studio conversation per run (A, B, C in the answer key). All content is fictional.

- `REFERENCE_run_A_blind_simulation.md`: output of a simulated blind run of Run A (a Claude subagent given only the built package and the documents, not the answer key). Use it as a baseline to compare against, not as the truth. Do not upload it to the agent.
