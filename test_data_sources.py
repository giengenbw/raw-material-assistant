SUBJECT: Gemeinsame Überprüfung der Kostenbasis für {{ part_numbers|join(', ') }}
---
Guten Tag {{ recipient_name }},

wir haben die Entwicklung des relevanten Marktindikators für {{ material_name }} im Zeitraum {{ observation_start }} bis {{ observation_end }} geprüft. {{ evidence_summary }}

Da Marktindikatoren nicht automatisch den tatsächlichen Beschaffungskosten eines Lieferanten entsprechen, möchten wir die Kostenbasis der genannten Teile gemeinsam und transparent überprüfen. Auf Basis der verfügbaren Informationen sehen wir einen möglichen Anpassungsbedarf von {{ '%.2f%%'|format(requested_reduction*100) if requested_reduction is not none else 'noch zu verifizieren' }}.

Bitte teilen Sie uns mit, welche Preisanpassung möglich ist. Falls Sie keine Reduzierung anbieten können, bitten wir um eine nachvollziehbare Darstellung der Material-, Energie-, Logistik-, Personal- und Wechselkursentwicklung.
