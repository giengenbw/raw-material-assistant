SUBJECT: Erforderliche Preisüberprüfung und Rückmeldung für {{ part_numbers|join(', ') }}
---
Guten Tag {{ recipient_name }},

unsere Auswertung für {{ material_name }} vom {{ observation_start }} bis {{ observation_end }} zeigt: {{ evidence_summary }} Unter Berücksichtigung der hinterlegten Kostenannahmen schlagen wir eine Preisreduzierung von {{ '%.2f%%'|format(requested_reduction*100) if requested_reduction is not none else 'einem noch gemeinsam festzulegenden Umfang' }} ab {{ requested_effective_date or 'dem nächsten Anpassungstermin' }} vor.

Bitte senden Sie uns bis {{ response_deadline or 'zum vereinbarten Termin' }} eine klare und nachvollziehbare Antwort. Sollte die Anpassung nicht möglich sein, erwarten wir eine prüfbare Kostenbrücke einschließlich Material, Energie, Personal, Logistik, Wechselkurs und Bestandsreichweite.
