import pytest
import os
import pandas as pd
from datetime import date
from spindle_token.pandas import tokenize
from spindle_token.opprl import OpprlV2 as v2

def test_spindle_token_consistency_dbt_pandas():
    """
    Test the Spindle Token generation via the Pandas adapter logic used in the dbt pipeline.
    This asserts that a known PII input consistently produces the exact 'golden vector' token output.
    """
    # 1. Provide the known test private key (the same one used in the standard test suite)
    test_private_key = b"""-----BEGIN PRIVATE KEY-----
MIIEvQIBADANBgkqhkiG9w0BAQEFAASCBKcwggSjAgEAAoIBAQDln+C4HlLMOLru
7888bbHIf7iG6d+uF7icTLsC7w4UD9dmDJpTwkdfy9LBaDzrSoLmclTfHjN6GIqe
auFDbzsI2OWnFzmpJnudD9W3NcsnNUvoXpOw8iEVbWSIQfPC9T9DIAl2ulY1diMN
p4/Xv4hjvT/MsKqrKtJsXoXsBG5elUnBUP49KZm/YFbeyVYbO1XMM0y1WXMHdmMQ
2u86D4Sk+J3lJh8pavHy26t06VdNnokh5YkylOYlk8dbfaKIsHwUgcGTCQsr5Ij7
YirqathiJw8DyZqKNj5D5gDg+L+NBw/JPQIG/WRmuZb8BDYD0H8vKe1K0T7yB3/n
HLqDFV9XAgMBAAECggEAa80gs1+tEGprvEQCX0TCa7Yme9Qtam6BgYN2Ypy3V8zO
G388LqltV7h5Y8pbmzz6clTnqm3jzeTaox/bTIzaQr+NJWI+dD54Vxa5h08uZmRb
lCZeoPozdPtL8LpBxdvcTNesCbzWPzgModryKWAmmGifHKouHbi3XCAOMG0uIaGB
wSdY5aCaIJ0jSV+gnrmpc6RiaX7PHAhe3ySahMW60MosSeQJdhCX+nkBhhjMQ01a
WdRnVcobcphLIHKNlwrZPnBcvIHrRGhXaamluOfP4GgDRlRhht7r3dwF7P18Ec8l
RQRgHUAQIQ3s0HsmEoq/Avt4LxzZhOGwo/FeozPTpQKBgQD9uywYspRnkfkSbXGa
y1qYewd+oJbfNOe1jcdagvhycOuI5wdYDS1PzbQRw+o4mK668SOQEcmbXd1WekWm
WS0aHvOeOOfXznhzsaDsxzGZd9t8mGt7jYUt8r4rpr1vbbvKukeG3oqjy9a3NhPz
xKAFOrYLqFlD6FQbP0q0zZ2nXQKBgQDnrYWgNhSDgQSJmjWa96l09KHZ582AV2gA
OcX7np8o8nkykCVZF5KQbzk/g2fyT+VrkyMFj7ort9fxA1GR+mqqEO7O2KhimgcP
ytrP/rV+Mum65Ugyo084rFDIrQnLECLxpxfil8U+E6L2JuFuZueK+gcMXAxRG2es
Lmy4TY26QwKBgEkaXlAXU46rjflzMuIIaOe5uqUPG6jfk0rJuIApb+94/UOKXKFP
2pg9if38VkVMKDuQMlDV7yImXxkFTX/p/YajGEmj15hj0mxy5wyRL4cp80DooT8N
vStJ3uSwu6+ZDBwSo30GLSeYGRrcJ895/SjEi6K8NEvOaj0XdSy2eQ+5AoGAUfmG
/5JDHejHxzyGXSfmkNiCcEzh3NiQlwvaLtcIb/+jvK1eWbDKjkqckgmX/RgiEDdG
vBAICrIJOWE4OpPFrBlDtnLY2dKwTvkzBUeVxmqTYyr/qdM5E8984hTAE1bJVoIO
JIIZK4bdMYW+XEcTBIzFc60aOpSc0UK3+1qNnGsCgYEApaaB8053CK8DyHFcNeIp
OLnIFEMaDperCdgWv1S8gGvGnh2bDKyccUW2BTO8BqMB47YkYXUvvH2kOGt5MmxK
dccych5YFsjF+0vDJ1hul5+ZiAA+yFQWUj07/jR+CVKUJMWb5j11jjtmpiTPhmkt
0HVXZ+f7Z8lmid8Fp/q6XVs=
-----END PRIVATE KEY-----
"""

    # 2. Simulate the dbt Pandas Model Input
    raw_df = pd.DataFrame([
        {
            "source_person_id": 1,
            "first_name": "LOUIS",
            "last_name": "PASTEUR",
            "gender_source_value": "M",
            "birth_datetime": date(1822, 12, 27),
        }
    ])

    col_mapping = {
        v2.first_name: "first_name",
        v2.last_name: "last_name",
        v2.gender: "gender_source_value",
        v2.birth_date: "birth_datetime",
    }

    # 3. Generate the token
    tokenized_df = tokenize(
        df=raw_df,
        col_mapping=col_mapping,
        tokens=[v2.token1],
        private_key=test_private_key
    )

    # 4. Verify against the Golden Vector
    # This vector MUST NOT CHANGE across any backend or environment
    expected_token = "nuyWVjxW1qEG729faKRkbSucaJqPxHg8Zdc/Tycs/cFxl7a+eWs6sl5QcErjAB5OXoOvtk3iEgvuNxBP43eRQbJl//C2k3gbBTlk3AJ9+Sg="
    actual_token = tokenized_df.iloc[0][v2.token1.name]

    assert actual_token == expected_token, f"Token mismatch! Expected {expected_token}, got {actual_token}"
    assert not pd.isna(actual_token), "Token should not be null for valid PII."
