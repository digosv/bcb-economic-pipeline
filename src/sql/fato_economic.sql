DELETE FROM BCB_FATO_ECONOMIC
where data_referencia
between (select min(data_referencia) from BCB_ECONOMIC_PIPELINE_STG)
and (select max(data_referencia) from BCB_ECONOMIC_PIPELINE_STG);
INSERT or ignore into BCB_FATO_ECONOMIC 
(data_referencia, codigo_serie, valor)
SELECT 
data_referencia,
codigo_serie,
valor
from BCB_ECONOMIC_PIPELINE_STG