import json
from types import SimpleNamespace

import pytest

from src.agent.agent import FlowState, PhoneCollectionAgent


@pytest.mark.asyncio
async def test_collecting_to_ready_to_confirm_transition() -> None:
    agent = PhoneCollectionAgent(backend_url="http://localhost:8000")
    agent.set_last_user_input(
        "nine eight seven six five four three two one zero", "en-IN"
    )

    payload = await agent.process_phone_digits(
        context=SimpleNamespace(),
        transcript="nine eight seven six five four three two one zero",
    )
    result = json.loads(payload)

    assert result["state"] == FlowState.READY_TO_CONFIRM.value
    assert result["valid"] is True
    assert result["count"] == 10
    assert result["digits"] == "9876543210"
    assert result["confirmation_prompt"]


@pytest.mark.asyncio
async def test_save_rejected_when_not_ready_to_confirm() -> None:
    agent = PhoneCollectionAgent(backend_url="http://localhost:8000")
    agent.set_last_user_input("yes", "en-IN")

    response = await agent.save_phone_number(context=SimpleNamespace())
    assert response == "Please confirm the number first."


@pytest.mark.asyncio
async def test_save_requires_affirmative_confirmation() -> None:
    agent = PhoneCollectionAgent(backend_url="http://localhost:8000")
    agent.set_last_user_input("9876543210", "en-IN")
    await agent.process_phone_digits(
        context=SimpleNamespace(),
        transcript="9876543210",
    )

    agent.set_last_user_input("no that is wrong", "en-IN")
    response = await agent.save_phone_number(context=SimpleNamespace())

    assert response == "I did not get a clear confirmation yet."


@pytest.mark.asyncio
async def test_duplicate_save_blocked_for_same_confirmation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    agent = PhoneCollectionAgent(backend_url="http://localhost:8000")
    agent.set_last_user_input("9876543210", "en-IN")
    await agent.process_phone_digits(
        context=SimpleNamespace(),
        transcript="9876543210",
    )

    async def fake_save_to_backend(parsed: str, transcript: str, language: str) -> bool:
        return True

    monkeypatch.setattr(agent, "_save_to_backend", fake_save_to_backend)

    agent.set_last_user_input("yes", "en-IN")
    first = await agent.save_phone_number(context=SimpleNamespace())
    second = await agent.save_phone_number(context=SimpleNamespace())

    assert first == "Saved successfully."
    assert second == "Saved successfully."


@pytest.mark.asyncio
async def test_backend_called_once_on_repeated_save_calls(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = {"count": 0}
    agent = PhoneCollectionAgent(backend_url="http://localhost:8000")
    agent.set_last_user_input("9876543210", "en-IN")
    await agent.process_phone_digits(
        context=SimpleNamespace(),
        transcript="9876543210",
    )

    async def fake_save_to_backend(parsed: str, transcript: str, language: str) -> bool:
        calls["count"] += 1
        return True

    monkeypatch.setattr(agent, "_save_to_backend", fake_save_to_backend)

    agent.set_last_user_input("yes", "en-IN")
    first = await agent.save_phone_number(context=SimpleNamespace())
    second = await agent.save_phone_number(context=SimpleNamespace())
    third = await agent.save_phone_number(context=SimpleNamespace())

    assert first == "Saved successfully."
    assert second == "Saved successfully."
    assert third == "Saved successfully."
    assert calls["count"] == 1


@pytest.mark.asyncio
async def test_failed_save_is_deduped_temporarily(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls = {"count": 0}
    agent = PhoneCollectionAgent(backend_url="http://localhost:8000")
    agent.set_last_user_input("9876543210", "en-IN")
    await agent.process_phone_digits(
        context=SimpleNamespace(),
        transcript="9876543210",
    )

    async def fake_save_to_backend(parsed: str, transcript: str, language: str) -> bool:
        calls["count"] += 1
        return False

    monkeypatch.setattr(agent, "_save_to_backend", fake_save_to_backend)
    agent.set_last_user_input("yes", "en-IN")

    first = await agent.save_phone_number(context=SimpleNamespace())
    second = await agent.save_phone_number(context=SimpleNamespace())

    assert first == "Save failed. Try again."
    assert second == "Save failed. Try again."
    assert calls["count"] == 1


@pytest.mark.asyncio
async def test_hindi_reply_language_selected_from_stt() -> None:
    agent = PhoneCollectionAgent(backend_url="http://localhost:8000")
    agent.set_last_user_input(
        "nau aath saat chhe paanch chaar teen do ek shunya", "hi-IN"
    )
    payload = await agent.process_phone_digits(
        context=SimpleNamespace(),
        transcript="nau aath saat chhe paanch chaar teen do ek shunya",
    )
    result = json.loads(payload)

    assert result["language"] == "hi"
    assert result["state"] == FlowState.READY_TO_CONFIRM.value
    assert "Is that correct?" in result["confirmation_prompt"]


@pytest.mark.asyncio
async def test_mixed_detection_persists_as_mixed_on_save(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, str] = {}
    agent = PhoneCollectionAgent(backend_url="http://localhost:8000")
    agent.set_last_user_input("nine aath saat 6 5 chaar 3 2 1 zero", "unknown")
    await agent.process_phone_digits(
        context=SimpleNamespace(),
        transcript="nine aath saat 6 5 chaar 3 2 1 zero",
    )

    async def fake_save_to_backend(parsed: str, transcript: str, language: str) -> bool:
        captured["language"] = language
        return True

    monkeypatch.setattr(agent, "_save_to_backend", fake_save_to_backend)

    agent.set_last_user_input("haan", "unknown")
    response = await agent.save_phone_number(context=SimpleNamespace())

    assert response == "Saved successfully."
    assert captured["language"] == "mixed"
