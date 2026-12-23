with months as (
    select distinct
        season,
        year,
        month,
        month_name,
        year_month
    from {{ ref('dim_date') }}
),

teams as (
    select distinct season, team_id
    from {{ ref('fact_team_match') }}
),

spine as (
    select
        t.season,
        t.team_id,
        m.year,
        m.month,
        m.month_name,
        m.year_month
    from teams as t
    inner join months as m
        on t.season = m.season
),

monthly as (
    select
        season,
        team_id,
        year(match_date) as year,
        month(match_date) as month,
        count(*) as matches_played,
        avg(points) as avg_points,
        sum(points) as points,
        sum(goals_for) as goals_for,
        sum(goals_against) as goals_against
    from {{ ref('fact_team_match') }}
    group by season, team_id, year(match_date), month(match_date)
)

select
    s.season,
    s.team_id,
    s.year,
    s.month,
    s.month_name,
    s.year_month,
    monthly.matches_played,
    monthly.avg_points,
    monthly.points,
    monthly.goals_for,
    monthly.goals_against
from spine as s
left join monthly
    on s.season = monthly.season
    and s.team_id = monthly.team_id
    and s.year = monthly.year
    and s.month = monthly.month
