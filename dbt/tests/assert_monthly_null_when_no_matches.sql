select *
from {{ ref('mart_team_monthly') }}
where matches_played is null
  and avg_points is not null
