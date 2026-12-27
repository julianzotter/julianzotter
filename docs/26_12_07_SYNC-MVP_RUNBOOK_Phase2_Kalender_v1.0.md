# SYNC-MVP Phase 2 — Kalender (M365 -> Google, einseitig) — Runbook v1.0
Status: CANDIDATE (Logik mit Fakes getestet, `python -m pytest tests`; **nicht** gegen echte Graph-/Google-Endpunkte gelaufen). Stand: 2026-12-27
Basis: Peer-Review 2026-11-23 (Kalender: ein Master, kein bidirektionaler ICS-Sync). Mail bleibt ohne Sync.

## TL;DR
- M365 Business = Master. Auftraggeber laden diese **eine** Adresse ein; RSVP/Teams laufen unveraendert dort.
- `tools/cal_mirror.py` schreibt nur **"Beschaeftigt"-Bloecke** (Zeitraum) in einen **eigenen** Google-Kalender. Kein Titel, keine Teilnehmer, kein Teams-Link, keine Einladungen (`sendUpdates=none`).
- Richtung Google -> M365 gibt es nicht (keine Schleifen, keine UID-Konflikte).
- Idempotent: Ziel-ID = `nv` + sha1(Graph-ID); Fingerprint-Tabelle (SQLite lokal); Graph `calendarView/delta`.

## Einrichtung
1. **Graph-App** (Entra, oeffentlicher Client, delegiert, nur `Calendars.Read`); Admin-Consent im Tenant pruefen. `pip install msal tzdata`.
2. **Google:** eigenen Kalender „NEXUS Busy" anlegen (ID in `GOOGLE_CALENDAR_ID`, endet auf `@group.calendar.google.com`; alles andere wird mit Exit 2 abgelehnt). OAuth-Client (Desktop), Scope `calendar.events`. `pip install google-auth-oauthlib` (nur fuer Login). **Wichtig:** App-Status „In Produktion"/intern setzen — im Testmodus laufen Refresh-Tokens nach 7 Tagen ab.
3. Env aus `sync.env.example.ps1` (Phase-2-Block) setzen.
4. `python tools\cal_mirror.py login-graph` (Device-Code) und `login-google --client-secret client.json`. `client.json` und Token-Dateien ausserhalb des Repos ablegen (Repo ist oeffentlich).
5. `python tools\cal_mirror.py run --dry-run` -> Zaehler pruefen, dann `run`.
6. `register_task_cal.ps1` (alle 15 min).

## Verhalten
- Gespiegelt werden `busy`, `tentative`, `oof`; uebersprungen: `free`, `workingElsewhere`, abgesagt, von dir abgelehnt.
- Serien: `calendarView` liefert Einzeltermine (Ausnahmen inklusive) — kein RRULE/VTIMEZONE-Handling noetig. Fehlen einem Serientermin `showAs`, `isAllDay` oder Antwortstatus, werden sie vom `seriesMaster` uebernommen (bei Bedarf einzeln nachgeladen); der Master selbst wird nicht gespiegelt.
- Fenster: -7 / +90 Tage. Alle 7 Tage Voll-Resync (Fenster rutscht, Waisen werden geloescht, am Ziel fehlende Bloecke neu angelegt). HTTP 410 -> sofort Voll-Resync.
- Ganztags: Mitternachtswerte aus Graph werden direkt als Datum uebernommen, andere Zeiten ueber `NEXUS_CAL_TZ` umgerechnet.
- Fehler: 429/5xx und Google-403-Ratenlimit mit Backoff (`Retry-After`); Config-Fehler -> Exit 2; Auth-Fehler -> Exit 4 + Heartbeat `/fail`.

## Grenzen / bewusst offen
- Google-Nutzer sehen nur „Beschaeftigt"; Termindetails nur in M365.
- Gmail „Einladungen automatisch hinzufuegen" fuer **Einladungen an die Google-Adresse** ausschalten, sonst entstehen Duplikate neben dem Spiegel.
- `calendarView/delta` unterstuetzt kein `$select` ([Graph-Doku](https://learn.microsoft.com/en-us/graph/delta-query-events)); es wird daher nicht gesendet. Graph liefert dadurch auch Betreff und Teilnehmer an das Skript, geschrieben oder gespeichert werden sie nicht.
- Fehlende Felder bei Serienterminen sind aus Berichten anderer Entwickler bekannt ([Beispiel](https://github.com/flectar/mail/pull/1079)), nicht aus der Graph-Doku.
- Serienfelder, Ganztags-Zeitzonenverhalten und Delta-Token-Lebensdauer sind hier **nicht live verifiziert**.
- Dry-Run liest Graph und Google, schreibt nichts und sendet keinen Heartbeat.

## Human-Gate vor Produktivbetrieb
- [ ] Admin-Consent / Conditional Access fuer `Calendars.Read` geklaert (Refresh-Token-Lebensdauer notiert)
- [ ] Google-App nicht im Testmodus
- [ ] Dry-Run mit echtem Kalender: Zahlen plausibel; stichprobenartig 5 Termine (inkl. Serie mit Ausnahme, Ganztags, abgesagt, abgelehnt) vergleichen
- [ ] Neuer Termin / Verschiebung / Absage in M365 erscheint nach <= 15 min korrekt in Google
- [ ] Teams-Einladung eines Auftraggebers: genau 1 Eintrag (M365), nur 1 Busy-Block (Google)
- [ ] Alarm bei abgelaufenem Token (Token-Cache loeschen -> Exit 4 + Heartbeat-Fail)
- [ ] Ziel-Kalender-ID ist NICHT der primaere Kalender
