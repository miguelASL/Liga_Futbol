select
    team_id,
    source_name,
    canonical_name,
    short_name
from {{ ref('team_names') }}
