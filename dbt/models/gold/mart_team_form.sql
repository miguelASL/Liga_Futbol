with ordered as (
    select
        season,
        team_id,
        match_date,
        result,
        points,
        row_number() over (
            partition by season, team_id
            order by match_date desc, match_id desc
        ) as recency_rank
    from {{ ref('fact_team_match') }}
)

select
    season,
    team_id,
    string_agg(result, '' order by match_date, recency_rank desc) as last_5_results,
    sum(points) as last_5_points,
    count(*) as last_5_played
from ordered
where recency_rank <= 5
group by season, team_id
