with source as (
    select * from {{ ref('br_matches') }}
),

typed as (
    select
        season,
        source_file,
        ingested_at,
        cast(strptime("Date", '%d/%m/%Y') as date) as match_date,
        cast("Time" as varchar) as kickoff_time,
        trim(cast(HomeTeam as varchar)) as home_team_source,
        trim(cast(AwayTeam as varchar)) as away_team_source,
        cast(FTHG as integer) as home_goals,
        cast(FTAG as integer) as away_goals,
        cast(FTR as varchar) as full_time_result,
        cast(HTHG as integer) as home_ht_goals,
        cast(HTAG as integer) as away_ht_goals,
        cast(HTR as varchar) as half_time_result,
        cast(HS as integer) as home_shots,
        cast("AS" as integer) as away_shots,
        cast(HST as integer) as home_shots_on_target,
        cast(AST as integer) as away_shots_on_target,
        cast(HF as integer) as home_fouls,
        cast(AF as integer) as away_fouls,
        cast(HC as integer) as home_corners,
        cast(AC as integer) as away_corners,
        cast(HY as integer) as home_yellow_cards,
        cast(AY as integer) as away_yellow_cards,
        cast(HR as integer) as home_red_cards,
        cast(AR as integer) as away_red_cards
    from source
)

select
    md5(
        season
        || '|'
        || cast(match_date as varchar)
        || '|'
        || home_team_source
        || '|'
        || away_team_source
    ) as match_id,
    *
from typed
