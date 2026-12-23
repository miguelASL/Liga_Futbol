select player_id, height_m
from {{ ref('fact_squad_snapshot') }}
where height_m < 1.5 or height_m > 2.2
