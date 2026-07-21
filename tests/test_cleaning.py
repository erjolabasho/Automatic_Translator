from src.utils.text_cleaning import clean_pair, too_long_or_ratio_bad

def test_clean_pair():
    s, t = clean_pair("“Përshëndetje”", "“Hello”")
    assert '"' in s and '"' in t

def test_ratio_filter():
    assert too_long_or_ratio_bad("shumë fjalë " * 200, "pak", max_len=256)
