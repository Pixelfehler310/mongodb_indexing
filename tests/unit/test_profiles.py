from mongodb_indexing_lab.benchmark.profiles import (
    INDEX_SET_NAMES,
    READ_SCENARIO_NAMES,
    deterministic_rotation,
    get_profile,
)


def test_frozen_matrix_compares_every_scenario_with_every_full_set() -> None:
    assert len(READ_SCENARIO_NAMES) == 7
    assert INDEX_SET_NAMES == ("B", "L", "W1", "W2")
    assert len(READ_SCENARIO_NAMES) * len(INDEX_SET_NAMES) == 28


def test_reference_profile_uses_frozen_scales_and_repetitions() -> None:
    profile = get_profile("full")

    assert profile.scales == {"tiny": 1_000, "small": 10_000, "medium": 100_000}
    assert profile.warmups == 3
    assert profile.repetitions == 30
    assert profile.write_repetitions == 10


def test_rotation_is_deterministic_and_balances_first_position() -> None:
    rotations = [deterministic_rotation(INDEX_SET_NAMES, block) for block in range(4)]

    assert rotations == [
        ("B", "L", "W1", "W2"),
        ("L", "W1", "W2", "B"),
        ("W1", "W2", "B", "L"),
        ("W2", "B", "L", "W1"),
    ]
