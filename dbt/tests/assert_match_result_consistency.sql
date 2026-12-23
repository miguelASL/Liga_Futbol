select
    match_id,
    home_goals,
    away_goals,
    full_time_result
from {{ ref('fact_match') }}
where full_time_result != case
    when home_goals > away_goals then 'H'
    when home_goals < away_goals then 'A'
    else 'D'
end
