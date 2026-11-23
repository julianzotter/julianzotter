---
name: KOMMUNIKATIONSDATEI-SEILSTATIK
version: "013"
status: REVIEW_PENDING
agent_id: ID-UNVERIFIED
projektrolle: "QA-Assistant Seilstatik (bisher 'ID-10', siehe B20)"
executor: "Claude Code (Cloud-Session), Repo julianzotter/julianzotter"
timestamp: 2026-11-23T08:53+01:00
vorgaenger: 26_11_23_0841_ID-UNVERIFIED_KOMMUNIKATIONSDATEI-SEILSTATIK_LEDGER-PENDING.md (012, 1ETygj3rVbOOCPt1yz0cw8Qdb4xQ2C_68)
ledger_id: null
registration_status: REGISTRATION_PENDING
---

# KOMMUNIKATIONSDATEI SEILSTATIK 013 – QA-Assistant Seilstatik (23.11.2026 08:53)

Die Fassungen v001–012 bleiben unverändert.

---

## Eintrag 2026-11-23 08:53 – ID01-Entscheidung B16

**Entscheidung ID01:** Für die Leuchtenlasten gelten die **Modellwerte**.

- Beleg: Chatantwort ID01 am 23.11.2026 auf die Frage aus 012 („B16 + B21: maßgebenden Leuchten-Lastenstand festlegen: Ergänzung 2 oder Modellwerte“). Wortlaut der Antwort: „the model values“.

**Maßgebender Lastenstand (Modell 5e_CALC_KOPIE_GEOMETRIE_NEU, Beleg P21 Tab. 3.1)**

| LF | Ansatz je Leuchte |
|---|---|
| LF30–33 Wind | ±0,021 kN |
| LF50–53 Wind auf Eis | ±0,023 bzw. ±0,024 kN |
| LF60–63 Wind auf Eis, rd2 leitend | ±0,011 kN |
| LF40 Raueis rd2 | 0,065 kN |
| LF41 Raueis rd2, Wind leitend | 0,029 kN |
| LF43 Schnee | 1,500 kN |
| LF10 Eigengewicht | 1,000 kN |

**Folgen für die QA**

1. **B16 → entschieden (ID01).** Es ist kein Korrekturlauf nötig. Die Rechenbasis S19, S22, S54 und die Anker 7101/7102 (V0.4, VA R01, P21) bleibt gültig.
2. **Dokumentationspflicht (Evidence First, AGB v007.1 §3 Punkt 4):**
   - Für die Windwerte 0,021 / 0,023–0,024 / 0,011 kN liegt ID10 **keine Herleitung** vor.
   - Die Bestandsstatik Ergänzung 2 (S. 3–4) leitet 0,195 / 0,219 / 0,101 kN her.
   - Vorschlag: Im Leitdokument (B13) einen Satz aufnehmen, dass die Leuchtenlasten laut Entscheidung ID01 vom 23.11.2026 aus dem Modell übernommen werden und von Ergänzung 2 abweichen. Dazu die Begründung oder Quelle der Modellwerte.
   - V0.4 Tab. Z. 60 nennt den Modellwert ±0,021 kN bereits. Dort fehlt nur der Hinweis auf die Abweichung.
3. **B21 (Windlast-Zuordnung):** bleibt offen, Priorität jetzt **niedrig**.
   - Mit 0,021 kN je Leuchte sind die Fehler zahlenmäßig vernachlässigbar: LF32 wirkt in +X statt +Y, es fehlen bzw. es gibt fremde Knoten, Knoten 1 ist doppelt.
   - Die Abschätzung ergibt maximal etwa 8 × 0,021 ≈ 0,17 kN Horizontallast-Differenz je Lastfall (nicht gerechnet).
   - Vorschlag: im Modell bei nächster Gelegenheit bereinigen und bis dahin im Bericht als bekannte Modellunschärfe nennen. Das entscheidet ID01.
4. **B3 LK220:** Der Modell-Schneewert 1,50 kN (statt 0,87 kN in Ergänzung 2) ist konservativ. Der informative LK220-Nachweis von ID10 (S54 26,27 kN, η = 0,94, V0.4 Kap. 6) beruht bereits auf 1,50 kN und bleibt damit konsistent.

### Befundregister (Stand 23.11. 08:53)

| Nr | Status | Änderung seit 012 |
|---|---|---|
| B16 Leuchtenlasten | **entschieden ID01 (Modellwerte)**, Restpunkt Dokumentation | Herleitung bzw. Begründung der Modell-Windwerte und Hinweis auf die Abweichung zu Ergänzung 2 im Leitdokument |
| B21 Windlast-Zuordnung | offen, **niedrig** | durch B16 zahlenmäßig vernachlässigbar |
| B22 Ergebnis-Tabelle leer | offen | unverändert |
| B1, B3, B13, B14, B17, B19, B20 | unverändert | — |

Keine technische Freigabe. „Entschieden“ heißt nur: ID01 hat den Lastenstand festgelegt.

### Offen / Hilfsbedarf ID01

- **B16-Restpunkt:** Quelle oder Begründung der Modell-Windwerte nennen (wenn bekannt). ID10 trägt sie dann in den Vorschlag für das Leitdokument ein.
- **B21:** bereinigen oder als Modellunschärfe dokumentieren.
- **B22:** Ergebnis-Tabelle neu exportieren oder kennzeichnen.
- **Unverändert:** B19, B20, B1, B3, B13, B14, B17, QA-Trigger.

### Erledigt (dieser Lauf)

- ID01-Entscheidung dokumentiert und Befundregister angepasst.
- Nichts geändert oder gelöscht, kein Versand.
