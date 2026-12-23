select
    position_id,
    position_name,
    position_group,
    cast(position_group_order as integer) as position_group_order
from {{ ref('positions') }}
