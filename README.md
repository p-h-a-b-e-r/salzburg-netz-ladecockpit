# Salzburg Netz Lade-Cockpit (Home Assistant Marketplace)

Eine offene **Home-Assistant-Integration** für Kundinnen und Kunden im Netzgebiet **Salzburg Netz (Netzebene 7)** – optimiert für den neuen **Leistungstarif (SNE-T-V 2027)** sowie die Niedriglast-Bonusfenster **SNAP** (Sommer) und **WiNAP** (Winter).

> **Warum dieses Projekt?**  
> Ab 1. Oktober 2027 wird in Salzburg der monatliche Leistungspreis anhand der **höchsten 15-Minuten-Leistungsspitze pro Monat** abgerechnet (2,10 €/kW netto bis 10 kW, darüber +50 % Zuschlag). Wer sein E-Auto ungesteuert mit 11 kW lädt, zahlt schnell über 200 € brutto/Jahr mehr Netzentgelt. Diese Integration berechnet laufend das exakte **15-Minuten-Energiebudget** (`:00`, `:15`, `:30`, `:45`), erkennt **SNAP & WiNAP** und steuert deine Wallbox (direkt oder über **evcc**) so, dass deine Monatsspitze sicher unter deinem Wunsch-Limit bleibt – **ohne Relais-Takten** und komplett lokal.

---

## Funktionen

* **Einrichtungs-Assistent (UI Config Flow):** Keine YAML-Dateien nötig – Energiezähler, Wallbox/evcc, Automarke und 15-Minuten-Limit einfach per Klick auswählen.
* **Herstellerunabhängig:** Funktioniert mit jedem in Home Assistant eingebundenen Smart-Meter-Ausleser (z. B. *HomeWizard P1*, *Shelly Pro 3EM*, *Fronius Smart Meter*, *SHRDZM*) und jeder Wallbox (direkt oder über *evcc*).
* **15-Minuten-Energiebudget:** Rechnet exakt im Viertelstunden-Takt des Smart Meters und federt kurze Haushaltsspitzen (z. B. Wasserkocher) ab, statt das Laden sofort abzubrechen.
* **Salzburg Netz Bonusfenster (SNAP & WiNAP):** Erkennt automatisch die -20-%-Netz-Arbeitspreis-Fenster (Apr–Sep 10–16 Uhr, Okt–Mär 23–05 Uhr).
* **Kosten- & Spitzen-Tracker:** Zeigt live die aktuelle Monatsspitze (kW) und den hochgerechneten monatlichen Leistungspreis (€ brutto).
* **Fahrzeug-Profile:** Sinnvolle Mindeststrom-Voreinstellungen je Automarke (z. B. VW ID-Serie / MEB, Tesla, Hyundai/Kia, Renault Zoe).

---

## Installation über den Home Assistant Marketplace (ab 2026.11 / 2026.12)

1. Öffne in Home Assistant **Einstellungen → Marketplace**.
2. Tippe oben rechts auf das **Drei-Punkte-Menü → Benutzerdefinierte Repositories** (*Custom repositories*).
3. Füge die URL dieses GitHub-Repositories ein (z. B. `https://github.com/p-h-a-b-e-r/salzburg-netz-ladecockpit`) und wähle als Typ **Integration**.
4. Suche anschließend im Marketplace nach **Salzburg Netz Lade-Cockpit**, klicke auf **Installieren** und starte Home Assistant neu.
5. Gehe zu **Einstellungen → Geräte & Dienste → Integration hinzufügen** und suche nach **Salzburg Netz Lade-Cockpit**.

---

## Erstellte Entitäten

Nach der Einrichtung stehen automatisch folgende Entitäten bereit:

| Entität | Beschreibung |
| :--- | :--- |
| `sensor.salzburg_netz_15min_budget_genutzt` | Aktueller Energiebezug im laufenden 15-Minuten-Fenster (kWh) |
| `sensor.salzburg_netz_15min_budget_auslastung` | Auslastung des 15-Minuten-Budgets (%) |
| `sensor.salzburg_netz_ziel_ladestrom` | Empfohlener / erlaubter Wallbox-Ladestrom (A) |
| `sensor.salzburg_netz_monatsspitze` | Bisherige höchste 15-Minuten-Leistung im laufenden Monat (kW) |
| `sensor.salzburg_netz_leistungspreis_monat` | Hochgerechneter monatlicher Leistungspreis (€ brutto, inkl. 10-kW-Knick) |
| `binary_sensor.salzburg_netz_bonusfenster` | `on`, wenn aktuell SNAP oder WiNAP aktiv ist |
| `number.salzburg_netz_spitzenlimit` | Einstellbares 15-Minuten-Hauslimit (kW, Standard 4,6 kW) |

---

## Lizenz & Hinweis

Veröffentlicht unter der **MIT-Lizenz**. Dies ist ein unabhängiges Open-Source-Community-Projekt und steht in keiner offiziellen Verbindung zur Salzburg AG oder Salzburg Netz GmbH. Tarifwerte basieren auf dem E-Control-Begutachtungsentwurf SNE-T-V 2027 und können jederzeit per Update angepasst werden. Nutzung auf eigene Gefahr!
