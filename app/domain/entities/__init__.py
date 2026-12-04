"""Entités du domaine métier."""

from app.domain.entities.user import User
from app.domain.entities.branche import Branche
from app.domain.entities.machine import Machine
from app.domain.entities.inspection import Inspection, CriticiteLevel
from app.domain.entities.anomalie import Anomalie

__all__ = ["User", "Branche", "Machine", "Inspection", "Anomalie", "CriticiteLevel"]
