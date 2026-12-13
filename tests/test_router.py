from genius_brain.domain.gears import Gear
from genius_brain.domain.models import RiskClass, TaskEnvelope
from genius_brain.domain.router import route_task


def _env(risk: RiskClass, budget: int = 8000, features: tuple[str, ...] = ()) -> TaskEnvelope:
    return TaskEnvelope(task_id="t1", goal="do thing", risk_class=risk, token_budget=budget, features=features)


def test_security_routes_to_max() -> None:
    assert route_task(_env(RiskClass.SECURITY)).gear is Gear.MAX


def test_default_high() -> None:
    assert route_task(_env(RiskClass.REASONING, 8000)).gear is Gear.HIGH


def test_sensitivity_delta_moves_gear() -> None:
    assert route_task(_env(RiskClass.REASONING), sensitivity_delta=0.40).gear is Gear.MAX
    assert route_task(_env(RiskClass.REASONING), sensitivity_delta=0.20).gear is Gear.HIGH
    assert route_task(_env(RiskClass.REASONING), sensitivity_delta=0.01).gear is Gear.LOW
