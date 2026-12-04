"""Standard-station free practice; sessions and replay remain memory-only."""

from contextlib import contextmanager
from time import monotonic
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Literal

from app.api.deps import require_roles
from app.models.user import User
from app.services.simulation_console.runtime import SimulationError
from app.services.simulation_console.console_station import console_station_package
from app.services.simulation_console.console_runtime import ConsoleSimulationService
from app.services.simulation_console.console_commands import operate


router = APIRouter()
AnyRole = Depends(require_roles("student", "teacher", "admin"))
reference_service = ConsoleSimulationService(console_station_package())
IDLE_SECONDS = 30 * 60
SWEEP_SECONDS = 60
_last_activity = {}
_in_flight = {}
_next_sweep = 0.0


def expire_idle_sessions():
    global _next_sweep
    now = monotonic()
    with reference_service.sessions_mutex:
        if now < _next_sweep:
            return
        _next_sweep = now + SWEEP_SECONDS
        expired = [sid for sid, last_used in _last_activity.items()
                   if now - last_used >= IDLE_SECONDS and sid not in _in_flight]
        for sid in expired:
            _last_activity.pop(sid)
            reference_service.sessions.pop(sid, None)
            reference_service.reference_states.pop(sid, None)


@contextmanager
def _using_session(session_id, owner_id):
    with reference_service.sessions_mutex:
        session = reference_service.sessions.get(session_id)
        if session is None or session.owner_id != owner_id:
            raise HTTPException(status_code=409, detail='仿真会话不存在或无权访问；请新建会话')
        _in_flight[session_id] = _in_flight.get(session_id, 0) + 1
    try:
        yield
    finally:
        with reference_service.sessions_mutex:
            _last_activity[session_id] = monotonic()
            remaining = _in_flight[session_id] - 1
            if remaining:
                _in_flight[session_id] = remaining
            else:
                del _in_flight[session_id]


class SessionRequest(BaseModel):
    source: Literal['reference'] = 'reference'
    interval_available: bool = True
    occupied_sections: list[str] = Field(default_factory=list)


class ButtonRequest(BaseModel):
    button: str
    version: int | None = None


class VersionRequest(BaseModel):
    version: int | None = None


class StepRequest(BaseModel):
    route_instance_id: str
    version: int | None = None


class ConsoleCommandRequest(BaseModel):
    type: Literal['SWITCH_TOTAL_NORMAL', 'SWITCH_TOTAL_REVERSE', 'SWITCH_SINGLE_LOCK',
                  'SWITCH_SINGLE_UNLOCK', 'SWITCH_SEAL', 'SWITCH_UNSEAL',
                  'SET_SWITCH_INDICATION', 'RESTORE_SWITCH_INDICATION',
                  'SET_SECTION_OCCUPANCY', 'CLEAR_SECTION_OCCUPANCY',
                  'CANCEL_ROUTE', 'REPEAT_OPEN_SIGNAL', 'MANUAL_UNLOCK_ROUTE',
                  'SIGNAL_SEAL', 'SIGNAL_UNSEAL', 'SIGNAL_LIGHT_ON', 'SIGNAL_LIGHT_OFF',
                  'SECTION_FAULT_UNLOCK', 'GUIDE_ARM', 'GUIDE_MAINTAIN', 'GUIDE_TOTAL_LOCK', 'GUIDE_TOTAL_UNLOCK',
                  'BLOCK_REQUEST', 'BLOCK_PEER_ACCEPT', 'BLOCK_RESET', 'BLOCK_ACCIDENT_RESET',
                  'BLOCK_DEPARTURE_AUX', 'BLOCK_RECEPTION_AUX', 'BLOCK_TOTAL_AUX', 'SIMULATE_TRAIN_STEP',
                  'SIMULATE_TRAIN_START', 'SIGNAL_FILAMENT_BREAK', 'SIGNAL_FILAMENT_RESTORE']
    target: str = Field(min_length=1, max_length=80)
    payload: dict = Field(default_factory=dict)
    pin: str | None = Field(default=None, max_length=32)
    version: int | None = None


def _call(action, *args):
    try:
        return action(*args)
    except SimulationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.get("/station")
def get_station(source: Literal['reference'] = 'reference', current_user: User = AnyRole) -> dict:
    package = console_station_package()
    if current_user.role == "student":
        return {k: v for k, v in package.items() if k not in {"routes", "source"}}
    return package


@router.post("/sessions")
def create_session(request: SessionRequest, current_user: User = AnyRole) -> dict:
    if request.occupied_sections and current_user.role not in {"teacher", "admin"}:
        raise HTTPException(status_code=403, detail="只有教师或管理员可预置占用场景")
    snapshot = _call(reference_service.new_session, current_user.id, request.interval_available, request.occupied_sections)
    with reference_service.sessions_mutex:
        _last_activity[snapshot['session_id']] = monotonic()
    return snapshot


@router.get("/sessions/{session_id}")
def get_snapshot(session_id: str, current_user: User = AnyRole) -> dict:
    with _using_session(session_id, current_user.id):
        return _call(reference_service.snapshot, session_id, current_user.id)


@router.get("/sessions/{session_id}/replay")
def get_replay(session_id: str, current_user: User = AnyRole) -> list[dict]:
    with _using_session(session_id, current_user.id):
        return _call(reference_service.replay_frames, session_id, current_user.id)


@router.post("/sessions/{session_id}/buttons")
def select_button(session_id: str, request: ButtonRequest, current_user: User = AnyRole) -> dict:
    with _using_session(session_id, current_user.id):
        return _call(reference_service.select_button, session_id, current_user.id, request.button, request.version)


@router.post("/sessions/{session_id}/clear-selection")
def clear_selection(session_id: str, request: VersionRequest, current_user: User = AnyRole) -> dict:
    with _using_session(session_id, current_user.id):
        return _call(reference_service.clear_selection, session_id, current_user.id, request.version)


@router.post("/sessions/{session_id}/advance")
def advance_train(session_id: str, request: StepRequest,
                  current_user: User = AnyRole) -> dict:
    with _using_session(session_id, current_user.id):
        return _call(reference_service.step_train, session_id, current_user.id, request.route_instance_id, request.version)


@router.post('/sessions/{session_id}/commands')
def console_command(session_id: str, request: ConsoleCommandRequest, current_user: User = AnyRole) -> dict:
    command = request.model_dump(exclude={'version'})
    with _using_session(session_id, current_user.id):
        return _call(operate, reference_service, session_id, current_user.id, command, request.version)
