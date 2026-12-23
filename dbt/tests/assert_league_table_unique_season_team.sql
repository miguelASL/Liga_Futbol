select
    season,
    team_id,
    count(*) as row_count
from {{ ref('mart_league_table') }}
group by season, team_id
having count(*) > 1
