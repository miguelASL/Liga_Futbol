with bounds as (
    select
        min(match_date) as min_date,
        max(match_date) as max_date
    from {{ ref('stg_matches') }}
),

spine as (
    select cast(generated_date as date) as date_day
    from bounds,
        unnest(generate_series(min_date, max_date, interval 1 day)) as t(generated_date)
)

select
    cast(strftime(date_day, '%Y%m%d') as integer) as date_key,
    date_day as date,
    year(date_day) as year,
    month(date_day) as month,
    day(date_day) as day,
    strftime(date_day, '%Y-%m') as year_month,
    case month(date_day)
        when 1 then 'Enero'
        when 2 then 'Febrero'
        when 3 then 'Marzo'
        when 4 then 'Abril'
        when 5 then 'Mayo'
        when 6 then 'Junio'
        when 7 then 'Julio'
        when 8 then 'Agosto'
        when 9 then 'Septiembre'
        when 10 then 'Octubre'
        when 11 then 'Noviembre'
        when 12 then 'Diciembre'
    end as month_name,
    dayofweek(date_day) as weekday_number,
    case
        when month(date_day) >= 7 then cast(year(date_day) as varchar) || '-' || right(cast(year(date_day) + 1 as varchar), 2)
        else cast(year(date_day) - 1 as varchar) || '-' || right(cast(year(date_day) as varchar), 2)
    end as season
from spine
