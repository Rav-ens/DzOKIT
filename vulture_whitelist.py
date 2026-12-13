from unittest.mock import Mock

from ru.hse.client.Client import Client
from ru.hse.IAuthorizationSource import IAuthorizationSource

# Client and its accessor are used by tests outside the src scan.
Client.get_account_manager
# The authorization interface exposes ping to client code.
IAuthorizationSource.ping
# Mock reads these attributes when a test calls a fake account source.
Mock.return_value
Mock.side_effect
