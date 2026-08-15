"""
Bank Class
"""

import os
import sys

# Use relative imports to ensure proper module resolution
if __name__ != '__main__':
    from .account import Account
    from .transaction import Transaction
else:
    sys.path.append(os.path.dirname(__file__))
    from account import Account
    from transaction import Transaction

from .operations import Operations
from .statements import Statements
from .audit import Audit
from .interest import Interest


class Bank(Operations, Statements, Audit, Interest):
    """Bank class that inherits from all operation modules"""

    def __init__(self):
        Operations.__init__(self, {}, {})
        Statements.__init__(self, {}, {})
        Audit.__init__(self)
        Interest.__init__(self)