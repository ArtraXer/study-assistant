from dataclasses import dataclass

MIN_EASE = 1.3


@dataclass(frozen=True)
class ReviewState:
    ease_factor: float
    interval_days: int
    repetitions: int


def next_state(state: ReviewState, quality: int) -> ReviewState:
    """SM-2. quality va de 0 (no me acordaba) a 5 (perfecto)."""
    if not 0 <= quality <= 5:
        raise ValueError("quality debe estar entre 0 y 5.")

    if quality < 3:
        # Fallo: se empieza de nuevo, pero el factor de facilidad no cambia
        # No se considera aprendida y se reinicia su intervalo.
        return ReviewState(state.ease_factor, 0, 0)

    if state.repetitions == 0:
        interval = 1
    elif state.repetitions == 1:
        interval = 6
    else:
        interval = round(state.interval_days * state.ease_factor)

    ease = state.ease_factor + 0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)
    
    return ReviewState(
        max(MIN_EASE, ease),
        interval,
        state.repetitions + 1
    )