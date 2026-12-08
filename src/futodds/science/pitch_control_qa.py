"""E07 #130: deterministic, uncalibrated time-to-intercept control margin."""
from dataclasses import dataclass
from math import hypot

from .spatial_exposure_qa import Pitch, _identifier, _int


@dataclass(frozen=True)
class TrackingPlayer:
    player_id: str
    x_cm: int
    y_cm: int
    vx_cm_s: int
    vy_cm_s: int


@dataclass(frozen=True)
class PitchControlMargin:
    home_seconds: float
    away_seconds: float

    @property
    def home_margin_seconds(self) -> float:
        """Positive means home reaches the point sooner; zero is a tie."""
        return self.away_seconds - self.home_seconds


def pitch_control_margin(
    pitch: Pitch,
    target_cm: tuple[int, int],
    home: tuple[TrackingPlayer, ...],
    away: tuple[TrackingPlayer, ...],
    *,
    observed_ms: int,
    available_ms: int,
    cutoff_ms: int,
    maximum_age_ms: int,
    reaction_ms: int,
    run_speed_cm_s: int,
) -> PitchControlMargin:
    """Compare earliest arrivals to a stationary target, not probabilities.

    Both sides must be caller-qualified complete and simultaneous on-field
    rosters in the same coordinate system. Timestamps share one time axis;
    availability is supplied provenance, not authenticated here.
    """
    observed = _int(observed_ms, 0, 2**63 - 1)
    available = _int(available_ms, observed, 2**63 - 1)
    cutoff = _int(cutoff_ms, available, 2**63 - 1)
    max_age = _int(maximum_age_ms, 0, 60_000)
    if cutoff - observed > max_age:
        raise ValueError("tracking frame is stale")
    reaction = _int(reaction_ms, 0, 2_000)
    speed = _int(run_speed_cm_s, 1, 1_500)
    tx, ty = pitch.coordinates(*target_cm)
    seen: set[str] = set()

    def earliest(side: tuple[TrackingPlayer, ...]) -> float:
        if type(side) is not tuple or not 1 <= len(side) <= 11:
            raise ValueError("on-field roster required for each side")
        times = []
        for player in side:
            ident = _identifier(player.player_id)
            if ident in seen:
                raise ValueError("player repeated within or across sides")
            seen.add(ident)
            x, y = pitch.coordinates(player.x_cm, player.y_cm)
            vx = _int(player.vx_cm_s, -1_500, 1_500)
            vy = _int(player.vy_cm_s, -1_500, 1_500)
            if vx * vx + vy * vy > 1_500**2:
                raise ValueError("velocity magnitude out of range")
            # Millisecond scaling avoids rounding projected displacements.
            dx = 1_000 * (tx - x) - reaction * vx
            dy = 1_000 * (ty - y) - reaction * vy
            times.append((reaction + hypot(dx, dy) / speed) / 1_000)
        return min(times)

    return PitchControlMargin(earliest(home), earliest(away))
