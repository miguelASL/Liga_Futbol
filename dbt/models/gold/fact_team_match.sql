with home_rows as (
    select
        match_id,
        season,
        date_key,
        match_date,
        home_team_id as team_id,
        away_team_id as opponent_team_id,
        true as is_home,
        home_goals as goals_for,
        away_goals as goals_against,
        home_shots as shots_for,
        away_shots as shots_against,
        home_shots_on_target as shots_on_target_for,
        away_shots_on_target as shots_on_target_against,
        home_corners as corners_for,
        away_corners as corners_against,
        home_yellow_cards as yellow_cards,
        home_red_cards as red_cards,
        full_time_result
    from {{ ref('fact_match') }}
),

away_rows as (
    select
        match_id,
        season,
        date_key,
        match_date,
        away_team_id as team_id,
        home_team_id as opponent_team_id,
        false as is_home,
        away_goals as goals_for,
        home_goals as goals_against,
        away_shots as shots_for,
        home_shots as shots_against,
        away_shots_on_target as shots_on_target_for,
        home_shots_on_target as shots_on_target_against,
        away_corners as corners_for,
        home_corners as corners_against,
        away_yellow_cards as yellow_cards,
        away_red_cards as red_cards,
        full_time_result
    from {{ ref('fact_match') }}
),

unioned as (
    select * from home_rows
    union all
    select * from away_rows
)

select
    match_id || '|' || team_id as team_match_id,
    match_id,
    season,
    date_key,
    match_date,
    team_id,
    opponent_team_id,
    is_home,
    goals_for,
    goals_against,
    goals_for - goals_against as goal_difference,
    shots_for,
    shots_against,
    shots_on_target_for,
    shots_on_target_against,
    corners_for,
    corners_against,
    yellow_cards,
    red_cards,
    case
        when goals_for > goals_against then 'W'
        when goals_for < goals_against then 'L'
        else 'D'
    end as result,
    case
        when goals_for > goals_against then 3
        when goals_for < goals_against then 0
        else 1
    end as points
from unioned
