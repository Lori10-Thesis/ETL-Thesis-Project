from collections import Counter


def compare_pipelines(errors_elt, errors_etl, raw_size, elt_size, etl_size):
    """
    Vergleicht beide Pipeline-Varianten anhand der gesammelten KPI-Metriken.

    KPI 1 – Vollständigkeit:      Anteil NULL_WERT-Fehler
    KPI 2 – Typkorrektheit:       Anteil TYP_VERLETZUNG-Fehler
    KPI 3 – Schema-Konsistenz:    Anteil SCHEMA_ABWEICHUNG-Fehler
    KPI 4 – Duplikate:            Anteil DUPLIKAT-Fehler
    KPI 5 – Erkennungszeitpunkt:  PRE_LOAD vs. POST_LOAD je Pipeline
    """

    def summarize(errors):
        types = Counter(e["fehlertyp"] for e in errors)
        phases = Counter(e["erkannt_in_phase"] for e in errors)
        persistiert = sum(1 for e in errors if e["persistiert"] is True)
        return types, phases, persistiert

    types_elt, phases_elt, persistiert_elt = summarize(errors_elt)
    types_etl, phases_etl, persistiert_etl = summarize(errors_etl)

    comparison = {
        # Rohdaten & Persistierung
        "raw_records":                  raw_size,
        "elt_persisted_records":        raw_size,   # ELT speichert alles ungefiltert
        "etl_persisted_records":        etl_size,   # ETL speichert nur bereinigte Daten

        # KPI 1 – Vollständigkeit
        "kpi1_null_werte_elt":          types_elt.get("NULL_WERT", 0),
        "kpi1_null_werte_etl":          types_etl.get("NULL_WERT", 0),

        # KPI 2 – Typkorrektheit
        "kpi2_typ_verletzungen_elt":    types_elt.get("TYP_VERLETZUNG", 0),
        "kpi2_typ_verletzungen_etl":    types_etl.get("TYP_VERLETZUNG", 0),

        # KPI 3 – Schema-Konsistenz
        "kpi3_schema_abweichungen_elt": types_elt.get("SCHEMA_ABWEICHUNG", 0),
        "kpi3_schema_abweichungen_etl": types_etl.get("SCHEMA_ABWEICHUNG", 0),

        # KPI 4 – Duplikate
        "kpi4_duplikate_elt":           types_elt.get("DUPLIKAT", 0),
        "kpi4_duplikate_etl":           types_etl.get("DUPLIKAT", 0),

        # KPI 5 – Erkennungszeitpunkt
        "kpi5_elt_erkannt_in_phase":    dict(phases_elt),
        "kpi5_etl_erkannt_in_phase":    dict(phases_etl),
        "kpi5_elt_fehler_persistiert":  persistiert_elt,   # Fehler bereits im Lake
        "kpi5_etl_fehler_persistiert":  persistiert_etl,   # Fehler nie im Lake
    }

    return comparison