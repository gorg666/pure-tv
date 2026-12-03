from puretv.optimize import PlanAction, PlanItem, parse_plan_text

SAMPLE = """profile=demo mode=safe
action,package,reason
disable,com.example.bloat,pm disable-user --user 0
skip_missing,com.example.ghost,not installed
skip_protected,com.example.core,listed in protected_packages
"""


def test_parse_plan_text():
  items = parse_plan_text(SAMPLE)
  assert len(items) == 3
  assert items[0] == PlanItem(
    "com.example.bloat", PlanAction.DISABLE, "pm disable-user --user 0"
  )
  assert items[1].action == PlanAction.SKIP_MISSING
  assert items[2].action == PlanAction.SKIP_PROTECTED


def test_parse_plan_without_header_line():
  text = "disable,com.foo,ok"
  items = parse_plan_text(text)
  assert len(items) == 1
  assert items[0].package == "com.foo"