import os
import dbt.config
import pandas as pd
from spindle_token.pandas import tokenize
from spindle_token.opprl import OpprlV2 as v2

def model(dbt, session):
    # Retrieve the upstream raw person table
    # This assumes a raw table with columns like source_person_id, first_name, last_name, etc.
    dbt.config(materialized="table")
    
    # 1. Fetch raw PII data
    raw_df = dbt.ref("raw_person_pii").to_pandas()
    
    # 2. Clean and normalize data (handle nulls, ensure strings)
    # The adapter handles a lot of the regex, trimming, and casing automatically,
    # but we should ensure the basic types are correct for the pandas backend.
    raw_df['first_name'] = raw_df['first_name'].astype(str).fillna("")
    raw_df['last_name'] = raw_df['last_name'].astype(str).fillna("")
    raw_df['gender_source_value'] = raw_df['gender_source_value'].astype(str).fillna("")
    
    # Ensure birth_date is a string in YYYY-MM-DD format or a proper date/datetime object
    # If it's a string, the adapter will parse it using the provided format string in DateAttribute
    raw_df['birth_datetime'] = pd.to_datetime(raw_df['birth_datetime']).dt.strftime('%Y-%m-%d')
    
    # 3. Retrieve the Project Salt (Private Key) from environment variables
    # This should be securely injected into your dbt execution environment
    private_key_pem = os.environ.get("SPINDLE_PRIVATE_KEY")
    if not private_key_pem:
        raise ValueError("SPINDLE_PRIVATE_KEY environment variable is not set. Cannot generate tokens.")
        
    private_key_bytes = private_key_pem.encode('utf-8')

    # 4. Define the mapping between raw columns and OPPRL PII Attributes
    # We use OPPRL v2 which is the most robust current standard
    col_mapping = {
        v2.first_name: "first_name",
        v2.last_name: "last_name",
        v2.gender: "gender_source_value",
        v2.birth_date: "birth_datetime",
    }
    
    # 5. Generate the tokens
    # We use v2.token1 which uses first initial, last name, gender, and birth date
    tokenized_df = tokenize(
        df=raw_df,
        col_mapping=col_mapping,
        tokens=[v2.token1],
        private_key=private_key_bytes
    )
    
    # 6. Select only the necessary columns to return to the DAG
    # We map the generated token back to the original source ID
    result_df = tokenized_df[['source_person_id', v2.token1.name]]
    
    # Rename the token column to something standard for the downstream OMOP model
    result_df = result_df.rename(columns={v2.token1.name: 'spindle_token'})
    
    return result_df
