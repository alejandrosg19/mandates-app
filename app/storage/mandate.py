"""This module defines the abstract class for the mandate repository"""

from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.mandate import Mandate


class AbstractMandateRepository(ABC):
    """Defines all operations that can be performed for mandates"""
    
    @abstractmethod
    def add(self, mandate: Mandate) -> None:
        """Store a new mandate"""
        pass
    
    @abstractmethod
    def update(self, mandate: Mandate) -> None:
        """Update an existing mandate"""
        pass
    
    @abstractmethod
    def find_by_id(self, mandate_id: str) -> Optional[Mandate]:
        """Find a mandate by ID"""
        pass
    
    @abstractmethod
    def find_by_release_id(self, release_id: str) -> List[Mandate]:
        """Find mandates by release ID"""
        pass

