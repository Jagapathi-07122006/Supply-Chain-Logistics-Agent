from abc import ABC, abstractmethod
class AgentAdapter(ABC):
    """Translation boundary; adapters must not alter domain calculations."""
    @abstractmethod
    def export(self, agent):
        raise NotImplementedError
