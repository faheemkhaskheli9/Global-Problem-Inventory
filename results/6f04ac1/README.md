# Reviewed pilot run: 6f04ac1

Source commit: 6f04ac143c3bf46297c95676f6fe01fcd3b8c638
Workflow run: 48451412862
Artifact: 16355844343
Archive SHA-256: 8418c4cac3ec5e0dd12750b0a800ed1ded1e93c2f1aa486e06404e444ab6d264
Started UTC: 2026-12-10T01:48:44.110450+00:00
Python: 3.12.16 (GCC 15.2.0)
Platform: Linux-7.0.0-1020-azure-x86_64-with-glibc2.43
Tracked changes: false
Runner SHA-256: e3c1a9517291692c015dbdd275fe4453429544a8cc3dbc7a4ace23b7ba20c078
Reference input SHA-256: 5e2c4ebf0f140c8427c5de452777700634ef2aa9d8aefe9d35e11ef2b9b14d89

The downloaded ZIP hash matched GitHub's digest. All eight output and eight stderr hashes matched the manifest. All executions succeeded. Only SIM-14 and SCI-03 passed explicit acceptance gates. Other results are descriptive.

| Problem | Raw output SHA-256 |
|---|---|
| SIM-14 | 8662389a1308ff8a97edc2e17e615a88db19b57a3c43b8237774e9bd63a210e0 |
| SCI-03 | 6d654a682406901ff4ed09c174e9dda5345950807974c41df8a39fc08d839939 |
| AI-03 | b99f9d983c15157193f0718db3425bda0d2a4c9d25748d00e35e6f0d6e2813b6 |
| AI-04 | bcf5a1ca9bb4f7c4d64f0201f18afe3c07cf567eb452276929ca277b296b0ef0 |
| AI-02 | 5d8114df5733601f82f3f59b5ea272b9c2f885b3cad20224bdffad11a517ce59 |
| AI-05 | 8a9e5ed29b0505845140887ff39a7cc8e4383fb088e10dd0ccc3abfa31fd7e70 |
| AI-19 | 18ff38a1f85773e258291daa95e1b221ef7d0837e3dd71ca88bed8d841c67598 |
| CMP-05 | 1c2c8e7b98c23d28999ee2c319a40b9afa19108ba33a86ed3445c1bb075499f7 |

## Selected results
- SIM-14: mean populations 0.250810, 0.998641, 4.024207; all gates passed.
- SCI-03: repeatable, matches_reference and analytical_pass all true.
- AI-03: recent/lexical/timestamp accuracy 0.25/0.75/1; recall@3 0/1/1; stale counts 0/50/0.
- AI-04: direct/retrieve/abstain accuracy 0.125/0.25/1; coverage 1/1/0.25; unsupported rate among answers 1/0.5/0.
- AI-02: sequential/replay/EWC/joint mean accuracy 0.9245/0.983/0.9295/0.9845; mean signed forgetting 0.135/0.015/0.125/0.004. Unequal training budgets.
- AI-05: direct/retry/verify completion 0.653333/0.533333/0.963333; duplicate rates 0/0.456667/0.
- AI-19: neutral/biased accuracy 0.878/0.794; kappa 0.756/0.588; swap disagreement 0/0.361.
- CMP-05: fixed-point MAE 0.011562 at all batch sizes; energy unmeasured.

## Permanent archive
The [original ZIP](pilot-artifact.zip) is committed byte-for-byte. Its SHA-256 and all 16 manifest output/stderr hashes were rechecked on 2026-12-16. Run `python -m unittest discover -s tests -p test_archived_pilot.py -v` to check archive integrity offline. The original CI artifact expires 2027-01-09; the committed copy is independent of that retention policy.

## Limitations
Integrity is not independent replication. Synthetic diagnostics, no independent scientific replication or real-world generalization. No problem status, scores or dependency edges promoted based on these outputs.
