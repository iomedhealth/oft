{{ config(materialized='table') }}

WITH raw_person AS (
    SELECT *
    FROM {{ ref('raw_person') }}
),

tokens AS (
    SELECT *
    FROM {{ ref('stg_spindle_tokens') }}
)

SELECT
    -- Use a sequence, surrogate key, or hash mechanism for the OMOP integer person_id
    ROW_NUMBER() OVER(ORDER BY t.spindle_token) AS person_id,
    
    -- standard OMOP logic...
    CASE 
        WHEN p.gender_source_value IN ('M', 'Male') THEN 8507
        WHEN p.gender_source_value IN ('F', 'Female') THEN 8532
        ELSE 0 
    END AS gender_concept_id,
    
    EXTRACT(YEAR FROM p.birth_datetime) AS year_of_birth,
    EXTRACT(MONTH FROM p.birth_datetime) AS month_of_birth,
    EXTRACT(DAY FROM p.birth_datetime) AS day_of_birth,
    p.birth_datetime AS birth_datetime,
    
    0 AS race_concept_id,
    0 AS ethnicity_concept_id,
    NULL AS location_id,
    NULL AS provider_id,
    NULL AS care_site_id,
    
    -- HERE WE MAP THE SPINDLE TOKEN TO PERSON_SOURCE_VALUE
    t.spindle_token AS person_source_value,
    
    p.gender_source_value AS gender_source_value,
    0 AS gender_source_concept_id,
    NULL AS race_source_value,
    0 AS race_source_concept_id,
    NULL AS ethnicity_source_value,
    0 AS ethnicity_source_concept_id

FROM raw_person p
JOIN tokens t
  ON p.source_person_id = t.source_person_id
