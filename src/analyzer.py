def compare_pipelines(errors_elt, errors_etl, raw_size, elt_size, etl_size):

    comparison = {
        "raw_records": raw_size,
        "elt_persisted_records": raw_size,  # alles gespeichert
        "etl_persisted_records": etl_size,
        "elt_errors_detected_late": len(errors_elt),
        "etl_errors_detected_early": len(errors_etl),
        "error_persistence_in_elt": True,
        "error_persistence_in_etl": False
    }

    return comparison