INSERT OR IGNORE INTO BCB_DIM_CALENDARIO
    (data_referencia, trimestre, semestre, ano, fim_de_semana)
SELECT DISTINCT
    data_referencia,
    (CAST(strftime('%m', data_referencia) AS INTEGER) - 1) / 3 + 1,
    (CAST(strftime('%m', data_referencia) AS INTEGER) - 1) / 6 + 1,
    CAST(strftime('%Y', data_referencia) AS INTEGER),
    CASE WHEN strftime('%w', data_referencia) IN ('0','6') THEN 1 ELSE 0 END
FROM BCB_ECONOMIC_PIPELINE_STG
WHERE data_referencia IS NOT NULL;