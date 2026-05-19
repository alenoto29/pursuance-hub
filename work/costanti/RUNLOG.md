# RUNLOG — costanti-updater

Cronologia append-only delle run della skill. Post-run agent appende un entry. Non riscrivere righe storiche.

Format entry:

```
## YYYY-MM-DD HH:MM — snapshot <YYYY-MM-DD>

- Severity: PASS | WARN | BLOCK
- Counters: updates=<N> | added=<N> | removed=<N> | skipped=<N> (R1=<N>, R2=<N>, FLAT=<N>)
- Re-issue rate: <N>%
- Rebrand candidates: <N> (in map=<N>, new proposed=<N>)
- Anomalie gate: <N> entry in anomalie_decisions.json
- Output: output/<YYYY-MM-DD>/{report.json, report.md, qa_report.md, updates_only.csv, added_only.csv, costanti_full_updated.csv, skipped.json}
- Note: <decisioni manuali, override --force, fix gotcha, ecc.>
```

---

<!-- Le run andranno qui. Più recente in fondo (append-only). -->
