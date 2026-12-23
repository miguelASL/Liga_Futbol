select
    match_id,
    count(*) as team_rows
from {{ ref('fact_team_match') }}
group by match_id
having count(*) != 2
