select
    m.season,
    m.home_team_id as team_id,
    m.away_team_id as opponent_team_id,
    count(*) as matches,
    sum(case when m.full_time_result = 'H' then 1 else 0 end) as wins,
    sum(case when m.full_time_result = 'D' then 1 else 0 end) as draws,
    sum(case when m.full_time_result = 'A' then 1 else 0 end) as losses,
    sum(m.home_goals) as goals_for,
    sum(m.away_goals) as goals_against
from {{ ref('fact_match') }} as m
group by m.season, m.home_team_id, m.away_team_id

union all

select
    m.season,
    m.away_team_id as team_id,
    m.home_team_id as opponent_team_id,
    count(*) as matches,
    sum(case when m.full_time_result = 'A' then 1 else 0 end) as wins,
    sum(case when m.full_time_result = 'D' then 1 else 0 end) as draws,
    sum(case when m.full_time_result = 'H' then 1 else 0 end) as losses,
    sum(m.away_goals) as goals_for,
    sum(m.home_goals) as goals_against
from {{ ref('fact_match') }} as m
group by m.season, m.away_team_id, m.home_team_id
