"""Import every ORM model so Base.metadata is complete (used by Alembic and tests)."""

from app.db.base import Base
from app.modules.audit.models import ActivityLog
from app.modules.auth.models import OtpCode
from app.modules.bookings.models import Booking
from app.modules.chat.models import ChatConversation, ChatMessage
from app.modules.contact.models import ContactMessage
from app.modules.leads.models import AdminNote, Lead, MarketingConsent
from app.modules.media.models import MediaAsset, Testimonial
from app.modules.packages.models import Package, PackageFeature
from app.modules.trainers.models import Trainer
from app.modules.users.models import Role, User, UserSession, user_roles

__all__ = [
    "ActivityLog",
    "AdminNote",
    "Base",
    "Booking",
    "ChatConversation",
    "ChatMessage",
    "ContactMessage",
    "Lead",
    "MarketingConsent",
    "MediaAsset",
    "OtpCode",
    "Package",
    "PackageFeature",
    "Role",
    "Testimonial",
    "Trainer",
    "User",
    "UserSession",
    "user_roles",
]
