select
    season,
    snapshot_date,
    count(*) as player_count,
    sum(market_value_eur) as squad_market_value_eur,
    avg(age) as avg_age,
    avg(height_m) as avg_height_m,
    count(distinct nationality) as nationality_count,
    min(contract_until) as earliest_contract_end,
    max(contract_until) as latest_contract_end
from {{ ref('fact_squad_snapshot') }}
group by season, snapshot_date
