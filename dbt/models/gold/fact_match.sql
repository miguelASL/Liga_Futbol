select
    m.match_id,
    m.season,
    d.date_key,
    m.match_date,
    m.kickoff_time,
    home.team_id as home_team_id,
    away.team_id as away_team_id,
    m.home_goals,
    m.away_goals,
    m.full_time_result,
    m.home_ht_goals,
    m.away_ht_goals,
    m.half_time_result,
    m.home_shots,
    m.away_shots,
    m.home_shots_on_target,
    m.away_shots_on_target,
    m.home_fouls,
    m.away_fouls,
    m.home_corners,
    m.away_corners,
    m.home_yellow_cards,
    m.away_yellow_cards,
    m.home_red_cards,
    m.away_red_cards,
    m.home_goals + m.away_goals as total_goals
from {{ ref('stg_matches') }} as m
inner join {{ ref('dim_date') }} as d
    on m.match_date = d.date
inner join {{ ref('dim_team') }} as home
    on m.home_team_source = home.source_name
inner join {{ ref('dim_team') }} as away
    on m.away_team_source = away.source_name
