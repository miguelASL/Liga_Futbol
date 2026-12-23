select
    md5(season || '|' || player_name) as player_id,
    season,
    shirt_number,
    player_name,
    nationality,
    preferred_foot,
    height_m,
    previous_club
from {{ ref('stg_squad') }}
