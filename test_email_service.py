SUBJECT: Datenbasierte Preisüberprüfung für {{ part_numbers|join(', ') }}
---
Guten Tag {{ recipient_name }},

für {{ material_name }} haben wir den Zeitraum {{ observation_start }} bis {{ observation_end }} ausgewertet. {{ evidence_summary }} Die Berechnung deutet auf einen möglichen Teilepreiseffekt von {{ '%.2f%%'|format(estimated_cost_effect*100) if estimated_cost_effect is not none else 'noch nicht belastbar quantifizierbar' }} hin. Dabei wurden Marktbewegung und Teilepreiswirkung ausdrücklich getrennt.

Wir bitten Sie, die Materialkostenbasis zu prüfen und eine Reduzierung von {{ '%.2f%%'|format(requested_reduction*100) if requested_reduction is not none else 'einem nachweisbaren Umfang' }} ab {{ requested_effective_date or 'dem nächsten möglichen Termin' }} zu bewerten. Bitte antworten Sie bis {{ response_deadline or 'zum vereinbarten Rückmeldetermin' }} mit einer prüfbaren Herleitung.
