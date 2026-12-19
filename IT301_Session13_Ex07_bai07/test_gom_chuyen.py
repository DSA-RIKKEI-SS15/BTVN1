from gom_chuyen import group_by_district, busiest


def test_scenario_main():
    trips = [
        ("CX101", "Ba Đình"), ("CX102", "Cầu Giấy"), ("CX103", "Ba Đình"),
        ("CX104", "Long Biên"), ("CX105", "Cầu Giấy"), ("CX106", "Ba Đình"),
        ("CX107", "Gia Lâm"),
    ]
    districts = ["Ba Đình", "Cầu Giấy", "Hai Bà Trưng"]
    groups = group_by_district(trips, districts)

    assert list(groups.keys()) == ["Ba Đình", "Cầu Giấy", "Hai Bà Trưng", "Khác"]
    assert groups["Ba Đình"] == ["CX101", "CX103", "CX106"]
    assert groups["Cầu Giấy"] == ["CX102", "CX105"]
    assert groups["Hai Bà Trưng"] == []
    assert groups["Khác"] == ["CX104", "CX107"]
    # Đảm bảo mỗi quận là một list độc lập
    assert groups["Ba Đình"] is not groups["Cầu Giấy"]
    assert groups["Ba Đình"] is not groups["Hai Bà Trưng"]
    assert busiest(groups) == "Ba Đình"


def test_no_trips():
    groups = group_by_district([], ["Ba Đình", "Cầu Giấy"])
    assert groups == {"Ba Đình": [], "Cầu Giấy": []}
    assert "Khác" not in groups
    assert busiest(groups) == "Ba Đình"


def test_all_outside_districts():
    trips = [("CX201", "Long Biên"), ("CX202", "Gia Lâm")]
    groups = group_by_district(trips, ["Ba Đình", "Cầu Giấy"])
    assert list(groups.keys()) == ["Ba Đình", "Cầu Giấy", "Khác"]
    assert groups["Ba Đình"] == []
    assert groups["Cầu Giấy"] == []
    assert groups["Khác"] == ["CX201", "CX202"]
    assert busiest(groups) == "Khác"


def test_empty_districts():
    assert group_by_district([], []) == {}
    assert busiest({}) is None

    trips = [("CX301", "Long Biên"), ("CX302", "Ba Đình")]
    groups = group_by_district(trips, [])
    assert groups == {"Khác": ["CX301", "CX302"]}
    assert busiest(groups) == "Khác"


def test_tie_and_long_district_name():
    # Hai quận bằng số chuyến -> lấy quận đứng trước
    trips_tie = [("CX401", "Cầu Giấy"), ("CX402", "Ba Đình")]
    groups_tie = group_by_district(trips_tie, ["Ba Đình", "Cầu Giấy"])
    assert busiest(groups_tie) == "Ba Đình"

    # Quận tên dài nhất nhưng ít chuyến nhất
    trips_long = [("CX501", "Ba Đình"), ("CX502", "Ba Đình"), ("CX503", "Hai Bà Trưng")]
    groups_long = group_by_district(trips_long, ["Hai Bà Trưng", "Ba Đình"])
    assert busiest(groups_long) == "Ba Đình"
