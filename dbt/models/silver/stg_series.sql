-- Capa SILVER: tipado y limpieza de la serie cruda (bronze).
with src as (select * from {{ ref('bronze_series') }})
select
    cast(idVariable as integer) as id_variable,
    cast(fecha as date)         as fecha,
    cast(valor as double)       as valor
from src
where valor is not null
