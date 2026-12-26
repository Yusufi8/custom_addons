"""Shared guard for this module's REST API routes."""
import logging
from functools import wraps

from odoo.exceptions import AccessError, UserError
from odoo.http import request

_logger = logging.getLogger(__name__)


def json_error(message, status):
    return request.make_json_response({'status': 'error', 'message': message}, status=status)


def api_guard(func):
    """Run a REST endpoint as the logged-in internal user, without sudo().

    - Portal and other non-internal users get 403.
    - Odoo's access rights and record rules decide what the user may read or change.
    - Any error rolls the transaction back, so nothing half-done is saved.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not request.env.user._is_internal():
            return json_error('Access denied: internal users only', 403)
        try:
            response = func(*args, **kwargs)
        except AccessError:
            request.env.cr.rollback()
            return json_error('Access denied', 403)
        except (UserError, ValueError, KeyError, TypeError) as e:
            request.env.cr.rollback()
            return json_error(str(e), 400)
        except Exception:
            request.env.cr.rollback()
            _logger.exception("API error in %s", func.__name__)
            return json_error('Internal server error', 500)
        if getattr(response, 'status_code', 200) >= 400:
            request.env.cr.rollback()
        return response
    return wrapper
