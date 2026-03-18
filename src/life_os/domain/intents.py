from enum import StrEnum


class Intent(StrEnum):
    EVENT = "event"
    FINANCE = "finance"
    WISHLIST = "wishlist"
    IDEA = "idea"
    SKILL = "skill"
    JOURNAL = "journal"
    UNKNOWN = "unknown"
