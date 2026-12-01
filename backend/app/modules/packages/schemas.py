from pydantic import BaseModel

from app.core.money import Money, money
from app.modules.packages.models import Package


class PackageOut(BaseModel):
    code: str
    name: str
    tier_label: str
    sessions: int
    validity_days: int
    price: Money
    price_per_session: Money
    ideal_for: str
    is_most_popular: bool
    features: list[str]

    @classmethod
    def from_model(cls, pkg: Package) -> "PackageOut":
        return cls(
            code=pkg.code,
            name=pkg.name,
            tier_label=pkg.tier_label,
            sessions=pkg.sessions,
            validity_days=pkg.validity_days,
            price=money(pkg.price_minor, pkg.currency),
            price_per_session=money(pkg.price_per_session_minor, pkg.currency),
            ideal_for=pkg.ideal_for,
            is_most_popular=pkg.is_most_popular,
            # Only verified/public claims are exposed (ADR-015).
            features=[f.label for f in pkg.features if f.is_public],
        )
