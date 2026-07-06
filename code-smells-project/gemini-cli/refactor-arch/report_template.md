# Referência: Template de Relatório de Auditoria

```markdown
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <project_name>
Stack:   <language> + <framework>
Files:   <X> analyzed | ~<Y> lines of code

## Summary
CRITICAL: <count> | HIGH: <count> | MEDIUM: <count> | LOW: <count>

## Findings

### [<SEVERITY>] <Anti-pattern Title>
File: <path/to/file.ext>:<start_line>-<end_line>
Description: <Descrição clara e concisa do problema.>
Impact: <Impacto no sistema (manutenibilidade, segurança, performance).>
Recommendation: <Sugestão de como corrigir o problema.>

---

(Repetir para cada finding)

================================
Total: <total_findings> findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```
