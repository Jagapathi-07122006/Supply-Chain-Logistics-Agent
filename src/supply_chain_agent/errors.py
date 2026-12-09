class AgentError(Exception):
    """Base exception for expected agent failures."""

class InputValidationError(AgentError, ValueError):
    """Raised when structured user input violates a tool contract."""

class ToolNotFoundError(AgentError, LookupError):
    """Raised when a requested tool is not registered."""

class DuplicateToolError(AgentError):
    """Raised when a tool name is registered more than once."""
