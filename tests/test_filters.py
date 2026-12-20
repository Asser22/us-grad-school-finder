from gradfinder import filters
from gradfinder.scorecard import to_school

RAW = {
    "id": 1, "school.name": "Example Tech", "school.city": "Austin", "school.state": "TX",
    "school.school_url": "example.edu", "school.ownership": 1, "school.women_only": 0,
    "latest.cost.tuition.out_of_state": 30000, "latest.academics.program_percentage.computer": 0.12,
}


def school(**kw):
    return {**to_school(RAW), **kw}


def test_to_school_flattens_and_names_ownership():
    s = to_school(RAW)
    assert s["name"] == "Example Tech" and s["ownership"] == "Public" and not s["women_only"]


def test_graduate_cs_programs_keeps_masters_and_phd_in_computing():
    progs = [
        {"code": "1101", "level": 3},  # bachelor's CS
        {"code": "1101", "level": 6},  # PhD CS
        {"code": "3070", "level": 5},  # MS data science
        {"code": "2601", "level": 6},  # PhD biology
    ]
    kept = filters.graduate_cs_programs(progs)
    assert [(p["code"], p["level"]) for p in kept] == [("1101", 6), ("3070", 5)]
    assert filters.graduate_cs_programs(progs, {filters.DOCTORAL}) == [{"code": "1101", "level": 6}]


def test_apply_filters_by_state_tuition_and_single_gender():
    schools = [
        school(),
        school(name="Far", state="CA"),
        school(name="Pricey", out_of_state_tuition=60000),
        school(name="No CS", computer_program_percentage=0),
        school(name="Women only", women_only=True),
    ]
    kept = filters.apply(schools, states={"TX"}, max_tuition=40000)
    assert [s["name"] for s in kept] == ["Example Tech"]
    assert len(filters.apply(schools, exclude_single_gender=False)) == 4


def test_gre_filter_drops_unchecked_and_required(tmp_path):
    csv = tmp_path / "gre.csv"
    csv.write_text("name,gre\nExample Tech,optional\nOther U,required\n")
    policies = filters.load_gre_policies(str(csv))
    schools = [school(), school(name="Other U"), school(name="Unchecked U")]
    assert [s["name"] for s in filters.apply(schools, gre_policies=policies)] == ["Example Tech"]
