from pathlib import Path

from claims_intake.run import _run_one
from tests.fakes import FakeBlock, FakeClient, FakeMessages, FakeResponse, FakeUsage


def test_end_turn_without_terminal_tool_is_escalated(tmp_path: Path) -> None:
    client = FakeClient(
        messages=FakeMessages(
            scripted=[
                FakeResponse(
                    content=[FakeBlock(type="text", text="I have gathered the initial facts.")],
                    stop_reason="end_turn",
                    usage=FakeUsage(input_tokens=12, output_tokens=8),
                )
            ]
        )
    )
    fixture = {
        "claim_id": "claim_backstop_test",
        "policy_id": "POL-TEST",
        "initial_message": "A claim with enough text to reach the fake model.",
        "clarification_responses": {},
    }

    result = _run_one(
        client=client,
        model="fake-model",
        fixture=fixture,
        policies={},
        run_dir=tmp_path,
        max_input_tokens=10_000,
        max_wall_clock_s=30.0,
    )

    assert result.error is None
    assert result.state is not None
    assert result.state.turn_count == 1
    assert result.session.outcome == "escalated"
    assert result.session.escalation is not None
    assert result.session.escalation["reason"] == "model_ended_without_terminal_tool"