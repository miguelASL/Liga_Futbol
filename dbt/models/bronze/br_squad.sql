select *
from {{ source('bronze', 'squad') }}
