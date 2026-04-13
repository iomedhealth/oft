import pytest
from datetime import date
import pandas as pd

from spindle_token.opprl import OpprlV2 as v2
from spindle_token.pandas import tokenize as tokenize_pandas

def test_tokenize_v2_matches_golden_vector(private_key):
    data = [
        {
            "first_name": "LOUIS",
            "last_name": "PASTEUR",
            "gender": "M",
            "birth_date": date(1822, 12, 27),
        }
    ]
    df = pd.DataFrame(data)

    tokens = tokenize_pandas(
        df,
        {
            v2.first_name: "first_name",
            v2.last_name: "last_name",
            v2.gender: "gender",
            v2.birth_date: "birth_date",
        },
        [v2.token1],
        private_key=private_key,
    )

    expected_data = [
        {
            "first_name": "LOUIS",
            "last_name": "PASTEUR",
            "gender": "M",
            "birth_date": date(1822, 12, 27),
            "opprl_token_1v2": "nuyWVjxW1qEG729faKRkbSucaJqPxHg8Zdc/Tycs/cFxl7a+eWs6sl5QcErjAB5OXoOvtk3iEgvuNxBP43eRQbJl//C2k3gbBTlk3AJ9+Sg=",
        }
    ]
    expected_df = pd.DataFrame(expected_data)

    from pandas.testing import assert_frame_equal
    assert_frame_equal(tokens.sort_values(by=list(tokens.columns)).reset_index(drop=True), expected_df.sort_values(by=list(expected_df.columns)).reset_index(drop=True))
