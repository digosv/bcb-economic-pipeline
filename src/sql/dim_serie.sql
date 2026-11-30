INSERT OR IGNORE INTO BCB_DIM_SERIE
	(codigo_serie, nome_serie, unidade, periodicidade)
SELECT DISTINCT 
	codigo_serie,
	nome_serie,
	unidade,
	periodicidade
FROM BCB_ECONOMIC_PIPELINE_STG
where data_referencia is not null 
