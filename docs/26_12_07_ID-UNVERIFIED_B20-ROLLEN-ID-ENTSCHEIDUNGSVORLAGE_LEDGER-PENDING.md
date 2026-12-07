---
name: B20-ROLLEN-ID-ENTSCHEIDUNGSVORLAGE
version: "001"
status: PROPOSAL_FOR_ID01
agent_id: ID-UNVERIFIED
executor: "Claude Code (Cloud-Session), Repo julianzotter/julianzotter"
timestamp: 2026-12-07
ledger_id: null
registration_status: REGISTRATION_PENDING
bezug: B20 (Kommunikationsdatei Seilstatik 011)
---

# B20 – Rollen-ID für den QA-Assistant Seilstatik: Entscheidungsvorlage an ID01

Alle Punkte sind Vorschläge. Wirksam wird nichts ohne ausdrückliche ID01-Entscheidung. Es gibt keine Selbstfreigabe.

## 1. Ausgangslage (belegt)
| Fakt | Quelle |
|---|---|
| Der QA-Assistant Seilstatik lief bisher unter „ID-10“ (Zuweisung 20.10.2026). | Kommunikationsdatei 011, Frontmatter |
| ID10 = Meta AI, INACTIVE; „Activation requires a new explicit ID01 decision“. | Manifest §4 (NEXUS-ROLES-v1.1); Matrix v1.2 (`nexus-platform/governance/ROLE-ID-CAPABILITY-MATRIX-v1.2.md`, Stand 2026-11-25, ENTWURF) |
| Der Executor der QA-Läufe ist Claude (Claude Code, Cloud-Session). | Frontmatter `executor` |
| ID06 = Claude: Implementierung, Parser/Registry, deterministische Tools, Evaluation, Tests, Regression. | Matrix v1.2, Manifest §4 |
| ID07 = DeepSeek, unabhängiger Auditor („never sole author and sole reviewer“). | Matrix v1.2 |
| Nach `_AGBS.md` v007.1 §4 steht die Rollen-ID nur im Dateinamen, wenn das Manifest sie belegt. | Kommunikationsdatei 011 |
| Dateien 006–010 tragen „ID10“ und bleiben als Historie unverändert. | Kommunikationsdatei 011, K2 |

## 2. Optionen
| Option | Inhalt | Pro | Contra |
|---|---|---|---|
| A | ID10 für den QA-Assistant reaktivieren | Dateien 006–010 bleiben konsistent | Manifest §4 und Matrix müssen geändert werden; ID10 wäre nicht mehr Meta AI (Historie); neue Kollision |
| **B (Empfehlung)** | **Keine neue ID. Ab sofort ID06 mit Funktionszusatz „QA Seilstatik“** | Durch Manifest belegt, keine Governance-Änderung, passt zur Matrix (Tests, Evaluation) | Dateien 006–010 behalten „ID10“ (Historie, mit Verweis auf diese Entscheidung) |
| C | Neue ID11 anlegen | Klare Trennung | Manifest-Änderung, mehr Rollenregister-Pflege, kein Bedarf belegt |

## 3. Empfehlung: Option B
- **Dateiname** künftig `YY_MM_DD_HHMM_ID06_THEMA_<Ledgernummer>.md`; Funktion „QA Seilstatik“ im Frontmatter `projektrolle`.
- **Unabhängigkeit:** ID06 darf nicht alleiniger Autor und Reviewer derselben Artefakte sein. QA gegen Arbeiten von ID02/ID03/ID01 ist zulässig. Eigene Werkzeuge von ID06 (z. B. `tools/sync_mvp.py`) brauchen Review durch ID02, ID03 oder ID07.
- **Rechte:** Das Label verleiht keine Plattformrechte. Maßgeblich sind die Connector-Berechtigungen. Merge ist für ID06 laut Matrix BLOCKED.
- **Historie:** Dateien 006–011 werden nicht umbenannt. Ein Verweis auf die ID01-Entscheidung kommt in die nächste Kommunikationsdatei.

## 4. Offene Punkte für ID01
1. Entscheidung A, B oder C (oder andere Kennung).
2. Bei B: Bestätigung, dass „ID06 + Funktionszusatz“ in `_AGBS.md` §4 und im Frontmatter-Schema zulässig ist.
3. Ledgernummer für diese Datei und für die Kommunikationsdateien 007–011 (B14).
4. Hinweis: Die Matrix v1.2 ist noch ENTWURF; die Umsetzungsgates (Manifest in Drive, `_FRONTMATTER.md`, unabhängiger Review) stehen nach dem Amendment vom 24.11. offen.

## 5. Nicht geprüft
- Der aktuelle Drive-Stand von Manifest und `_AGBS.md` (nur GitHub-Spiegel gelesen).
- Ob seit 25.11. weitere Rollenentscheidungen existieren.
