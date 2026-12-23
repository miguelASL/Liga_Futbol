with aggregated as (
    select
        season,
        team_id,
        count(*) as played,
        sum(case when result = 'W' then 1 else 0 end) as won,
        sum(case when result = 'D' then 1 else 0 end) as drawn,
        sum(case when result = 'L' then 1 else 0 end) as lost,
        sum(goals_for) as goals_for,
        sum(goals_against) as goals_against,
        sum(goals_for) - sum(goals_against) as goal_difference,
        sum(points) as points
    from {{ ref('fact_team_match') }}
    group by season, team_id
)

select
    a.season,
    a.team_id,
    t.canonical_name,
    t.short_name,
    a.played,
    a.won,
    a.drawn,
    a.lost,
    a.goals_for,
    a.goals_against,
    a.goal_difference,
    a.points,
    rank() over (
        partition by a.season
        order by a.points desc, a.goal_difference desc, a.goals_for desc, t.canonical_name
    ) as table_rank
from aggregated as a
inner join {{ ref('dim_team') }} as t
    on a.team_id = t.team_id
