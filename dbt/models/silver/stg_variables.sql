-- Capa SILVER: dimensión de variables (catálogo del BCRA).
select
    cast(idVariable as integer) as id_variable,
    descripcion,
    categoria
from {{ ref('dim_variables') }}
