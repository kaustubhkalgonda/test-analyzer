from v4_baseline import find_outlier, find_baseline_mad

def test_find_outlier():
    mad, baseline_median, duration_metric = find_baseline_mad()
    result = find_outlier(mad, baseline_median, duration_metric)
    expected_result = [1, 33, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60]
    assert result == expected_result

def test_find_baseline_median():
    mad, baseline_median, duration_metric = find_baseline_mad()
    assert mad == 0.37
    assert baseline_median == 18.39