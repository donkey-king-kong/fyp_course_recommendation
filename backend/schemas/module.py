from __future__ import annotations
from typing import Literal, Optional
from pydantic import BaseModel, Field

# The prerequisite rule shared with the chat and the recommender, not the flat unlock-graph list.
class ModulePrerequisiteRule(BaseModel):
    source: Literal["reviewed", "catalog", "pending", "not-listed"] = Field(
        description="Where the rule comes from: a reviewed rule, the official catalog entries (unreviewed), pending approval, or not listed.",
        examples=["reviewed"],
    )
    groups: list[list[str]] = Field(
        default_factory=list,
        description="Reviewed rule only. Alternatives (OR) between groups, all codes inside a group required (AND). An empty group means no course prerequisite.",
        examples=[[["SC1004"], ["MH2802"]]],
    )
    other_conditions: list[str] = Field(
        default_factory=list,
        description="Reviewed rule only. Catalog entries without a course code, such as a year standing, as written.",
        examples=[["Year 3 Standing"]],
    )
    catalog_entries: list[str] = Field(
        default_factory=list,
        description="Catalog source only. Official entries exactly as written; an entry ending in OR marks an alternative.",
        examples=[[]],
    )
    summary: str = Field(
        description="One plain-English line for display.",
        examples=["SC1004 or MH2802"],
    )

# One module card/detail returned by the modules API.
class ModuleSummary(BaseModel):
    code: str
    title: str
    au: Optional[float]
    faculty: Optional[str]
    description: Optional[str]
    level: Optional[int]
    categories: list[str]
    recommendation_tags: list[str]
    mpe_specialisations: list[str]
    latest_year: Optional[str]
    latest_semester: Optional[str]
    is_current_semester: bool
    not_available_to_programme: Optional[str]
    prerequisite_rule: ModulePrerequisiteRule = Field(description="The prerequisite rule to show students. Prefer this over `prerequisites`.")
    prerequisites: list[str] = Field(description="Flat list from the unlock graph. It loses AND/OR and can miss codes; use `prerequisite_rule` for display.")
    unlocks: list[str] = Field(description="Modules whose flat unlock-graph list contains this module.")
    prerequisite_count: int = Field(description="Length of the flat unlock-graph `prerequisites` list, not of the prerequisite rule.")
    unlock_count: int = Field(description="Length of `unlocks`.")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "code": "CC0002",
                    "title": "Navigating The Digital World",
                    "au": 2.0,
                    "faculty": "CSC",
                    "description": None,
                    "level": 0,
                    "categories": ["CORE"],
                    "recommendation_tags": [],
                    "mpe_specialisations": [],
                    "latest_year": "2026",
                    "latest_semester": "1",
                    "is_current_semester": True,
                    "not_available_to_programme": None,
                    "prerequisite_rule": {
                        "source": "catalog",
                        "groups": [],
                        "other_conditions": [],
                        "catalog_entries": [],
                        "summary": "None listed",
                    },
                    "prerequisites": [],
                    "unlocks": [],
                    "prerequisite_count": 0,
                    "unlock_count": 0,
                }
            ]
        }
    }

# Paginated list response so the frontend does not fetch all modules at once.
class ModuleListResponse(BaseModel):
    items: list[ModuleSummary]
    total: int
    limit: int
    offset: int

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "items": [
                        {
                            "code": "CC0002",
                            "title": "Navigating The Digital World",
                            "au": 2.0,
                            "faculty": "CSC",
                            "description": None,
                            "level": 0,
                            "categories": ["CORE"],
                            "recommendation_tags": [],
                            "mpe_specialisations": [],
                            "latest_year": "2026",
                            "latest_semester": "1",
                            "is_current_semester": True,
                            "not_available_to_programme": None,
                            "prerequisite_rule": {
                                "source": "catalog",
                                "groups": [],
                                "other_conditions": [],
                                "catalog_entries": [],
                                "summary": "None listed",
                            },
                            "prerequisites": [],
                            "unlocks": [],
                            "prerequisite_count": 0,
                            "unlock_count": 0,
                        }
                    ],
                    "total": 1,
                    "limit": 5,
                    "offset": 0,
                }
            ]
        }
    }

# Valid database-backed filter values for frontend dropdowns.
class ModuleFilterOptionsResponse(BaseModel):
    faculties: list[str]
    levels: list[int]
    categories: list[str]

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "faculties": ["CE", "CSC"],
                    "levels": [0, 1, 2, 3, 4],
                    "categories": ["CORE", "GERP", "GLOAD", "MLOAD"],
                }
            ]
        }
    }
