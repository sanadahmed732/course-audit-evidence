{{ config(materialized='incremental', unique_key='trip_id') }}

    coalesce(members.member_id, -1) as member_id,
left join {{ ref('stg_members') }} as members on members.member_id = trips.member_id{% if is_incremental() %}