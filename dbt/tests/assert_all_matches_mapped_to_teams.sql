select s.match_id
from {{ ref('stg_matches') }} as s
left join {{ ref('fact_match') }} as f
    on s.match_id = f.match_id
where f.match_id is null
