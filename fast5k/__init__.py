"""
Fast5K Taiwan Runner Registration Package
"""

from .core.register_runner import TaiwanRunnerRegistration
from .main import cli, RegistrationConfig

__all__ = ['TaiwanRunnerRegistration', 'cli', 'RegistrationConfig']

if __name__ == "__main__":
    cli()
