select
    p.player_id,
    s.season,
    s.snapshot_date,
    s.shirt_number,
    s.player_name,
    pos.position_id,
    s.position_name,
    pos.position_group,
    s.age,
    s.nationality,
    s.height_m,
    s.preferred_foot,
    s.signed_on,
    s.previous_club,
    s.contract_until,
    year(s.contract_until) as contract_end_year,
    s.market_value_eur
from {{ ref('stg_squad') }} as s
inner join {{ ref('dim_player') }} as p
    on s.season = p.season
    and s.player_name = p.player_name
inner join {{ ref('dim_position') }} as pos
    on s.position_name = pos.position_name
