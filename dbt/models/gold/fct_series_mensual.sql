-- Capa GOLD: hecho de métricas mensuales por variable, listo para BI/serving.
select
    s.id_variable,
    v.descripcion,
    date_trunc('month', s.fecha) as mes,
    count(*)               as observaciones,
    round(avg(s.valor), 2) as valor_promedio,
    min(s.valor)           as valor_min,
    max(s.valor)           as valor_max
from {{ ref('stg_series') }} s
join {{ ref('stg_variables') }} v on v.id_variable = s.id_variable
group by 1, 2, 3
