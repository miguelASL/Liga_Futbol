with source as (
    select * from {{ ref('br_squad') }}
)

select
    season,
    source_file,
    ingested_at,
    cast(strptime(snapshot_date, '%Y-%m-%d') as date) as snapshot_date,
    cast(Dorsal as integer) as shirt_number,
    trim(cast(Jugador as varchar)) as player_name,
    trim(cast("Posición" as varchar)) as position_name,
    cast(Edad as integer) as age,
    trim(cast("Nacionalidad(es)" as varchar)) as nationality,
    case
        when cast(Altura as double) > 3 then cast(Altura as double) / 100.0
        else cast(Altura as double)
    end as height_m,
    trim(cast("Pie Dominante" as varchar)) as preferred_foot,
    cast(strptime("Fecha de Fichaje", '%d/%m/%Y') as date) as signed_on,
    trim(cast(Procedencia as varchar)) as previous_club,
    cast(strptime("Contrato Hasta", '%d/%m/%Y') as date) as contract_until,
    cast(
        replace(
            regexp_replace(cast("Valor de Mercado" as varchar), '[^0-9,]', '', 'g'),
            ',',
            '.'
        ) as double
    ) * 1000000 as market_value_eur
from source
