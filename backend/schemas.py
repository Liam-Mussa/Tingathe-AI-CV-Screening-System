<<<<<<< HEAD
"""Pydantic request and response contracts for the API.

The database uses UUIDs and snake_case names. The response models intentionally
also expose a few frontend-friendly aliases (for example ``cat`` and
``closing_date``) so the React client can consume the API without knowing the
storage details.
"""
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from scoring.criteria import FIXED_CRITERION_TYPES, FIXED_SCORING_CRITERIA, criterion_key


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=200)
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=8, max_length=200)
    password_confirmation: str | None = Field(default=None, min_length=8, max_length=200)
    phone: str | None = Field(default=None, max_length=40)
    district: str | None = Field(default=None, max_length=120)
    preferred_language: str = Field(default="en", max_length=10)
    consent: bool = False


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=1, max_length=200)


class UserResponse(APIModel):
    id: str
    email: str
    full_name: str
    name: str | None = None
    phone: str | None = None
    district: str | None = None
    role: Literal["applicant", "director"]
    preferred_language: str = "en"
    is_active: bool = True
    created_at: datetime | None = None


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class CriterionRequest(BaseModel):
    criterion_type: Literal["qualification", "skill", "experience", "keyword"] = "keyword"
    label: str = Field(min_length=1, max_length=200)
    required_value: str | None = Field(default=None, max_length=200)
    weight: float = Field(default=0, ge=0, le=100)
    is_mandatory: bool = False
    is_applicable: bool = True


class CriterionResponse(APIModel):
    id: str
    criterion_type: str
    label: str
    required_value: str | None = None
    weight: float
    is_mandatory: bool = False
    is_applicable: bool = True


class VacancyRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    category: str = Field(default="General", min_length=1, max_length=120)
    summary: str | None = None
    description: str | None = None
    employment_type: str | None = Field(default=None, max_length=40)
    image_key: str | None = Field(default=None, max_length=60)
    status: Literal["draft", "open", "closed", "archived"] = "draft"
    closing_date: date | None = None
    criteria: list[CriterionRequest] = Field(default_factory=list)

    @model_validator(mode="after")
    def scoring_criteria_are_fixed(self):
        if not self.criteria:
            return self
        expected = {
            criterion_key(label): weight
            for label, weight in FIXED_SCORING_CRITERIA
        }
        expected_types = {
            criterion_key(label): criterion_type
            for label, criterion_type in FIXED_CRITERION_TYPES.items()
        }
        supplied = {}
        for criterion in self.criteria:
            key = criterion_key(criterion.label)
            if key in supplied or key not in expected:
                raise ValueError("Screening criteria are fixed and cannot be changed")
            if abs(criterion.weight - expected[key]) > 0.001:
                raise ValueError("Screening criteria weights are fixed and cannot be changed")
            if (
                criterion.criterion_type != expected_types[key]
                or criterion.is_mandatory
            ):
                raise ValueError("Screening criterion behavior is fixed and cannot be changed")
            supplied[key] = criterion.weight
        if set(supplied) != set(expected):
            raise ValueError("All six fixed screening criteria are required")
        if self.status == "open" and not any(
            criterion.is_applicable for criterion in self.criteria
        ):
            raise ValueError("An open vacancy needs at least one applicable criterion")
        return self


class VacancyResponse(APIModel):
    id: str
    title: str
    category: str = "General"
    cat: str = "General"
    summary: str | None = None
    description: str | None = None
    employment_type: str | None = None
    type: str | None = None
    image_key: str | None = None
    img: str | None = None
    status: str
    closing_date: date | None = None
    closes: str | None = None
    applicants: int = 0
    criteria: list[CriterionResponse] = Field(default_factory=list)
    created_at: datetime | None = None


class ApplicationDecisionRequest(BaseModel):
    decision: Literal["shortlist", "hold", "not_shortlisted"]
    note: str | None = Field(default=None, max_length=5000)


class CriterionScoreResponse(APIModel):
    criterion_id: str
    label: str
    criterion_type: str
    matched: bool
    score: float
    weight: float
    is_applicable: bool = True
    explanation: str
    evidence: str | None = None


class ApplicationDocumentResponse(APIModel):
    id: str
    doc_type: str
    original_name: str
    mime_type: str | None = None
    size_bytes: int | None = None
    uploaded_at: datetime | None = None


class ApplicantEvidenceResponse(APIModel):
    id: str
    item_type: str
    value: str
    institution: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    source_snippet: str | None = None
    confidence: float | None = None


class ApplicationResponse(APIModel):
    id: str
    vacancy_id: str
    vacancyId: str | None = None
    vacancy_title: str | None = None
    legacy_vacancy_id: int | None = None
    applicant_id: str
    name: str
    email: str | None = None
    phone: str | None = None
    district: str | None = None
    note: str | None = None
    cover_note: str | None = None
    files: list[str] = Field(default_factory=list)
    extraction_status: str | None = None
    ext: str | None = None
    score: float | None = None
    status: int = 0
    status_label: str = "Received"
    decision: str = "Undecided"
    decided_by: str | None = None
    decidedBy: str | None = None
    created_at: datetime | None = None
    createdAt: str | None = None
    scores: list[float] | None = None
    criterion_scores: list[CriterionScoreResponse] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class ApplicationReviewResponse(ApplicationResponse):
    documents: list[ApplicationDocumentResponse] = Field(default_factory=list)
    profile_items: list[ApplicantEvidenceResponse] = Field(default_factory=list)


class AuditResponse(BaseModel):
    id: int
    actor: str = "System"
    action: str
    item: str | None = None
    entity_type: str | None = None
    entity_id: str | None = None
    metadata: dict | None = None
    created_at: datetime | None = None
    row: list[str] = Field(default_factory=list)


class ReportResponse(BaseModel):
    format: Literal["csv", "pdf"]
    filename: str
    download_url: str


class PasswordResetRequest(BaseModel):
    email: str = Field(min_length=3, max_length=320)


class PasswordResetConfirm(BaseModel):
    token: str = Field(min_length=32, max_length=500)
    password: str = Field(min_length=8, max_length=200)
    password_confirmation: str = Field(min_length=8, max_length=200)

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.password_confirmation:
            raise ValueError("Password confirmation does not match")
        if len(self.password) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not any(ch.isupper() for ch in self.password) or not any(ch.isdigit() for ch in self.password):
            raise ValueError("Password must include one uppercase letter and one number")
        return self


class NotificationResponse(APIModel):
    id: str
    category: str
    title: str
    message: str
    is_read: bool
    created_at: datetime
=======
"""Pydantic request and response contracts for the API.

The database uses UUIDs and snake_case names. The response models intentionally
also expose a few frontend-friendly aliases (for example ``cat`` and
``closing_date``) so the React client can consume the API without knowing the
storage details.
"""
from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from scoring.criteria import FIXED_CRITERION_TYPES, FIXED_SCORING_CRITERIA, criterion_key


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=200)
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=8, max_length=200)
    password_confirmation: str | None = Field(default=None, min_length=8, max_length=200)
    phone: str | None = Field(default=None, max_length=40)
    district: str | None = Field(default=None, max_length=120)
    preferred_language: str = Field(default="en", max_length=10)
    consent: bool = False


class LoginRequest(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=1, max_length=200)


class UserResponse(APIModel):
    id: str
    email: str
    full_name: str
    name: str | None = None
    phone: str | None = None
    district: str | None = None
    role: Literal["applicant", "director"]
    preferred_language: str = "en"
    is_active: bool = True
    created_at: datetime | None = None


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class CriterionRequest(BaseModel):
    criterion_type: Literal["qualification", "skill", "experience", "keyword"] = "keyword"
    label: str = Field(min_length=1, max_length=200)
    required_value: str | None = Field(default=None, max_length=200)
    weight: float = Field(default=0, ge=0, le=100)
    is_mandatory: bool = False
    is_applicable: bool = True


class CriterionResponse(APIModel):
    id: str
    criterion_type: str
    label: str
    required_value: str | None = None
    weight: float
    is_mandatory: bool = False
    is_applicable: bool = True


class VacancyRequest(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    category: str = Field(default="General", min_length=1, max_length=120)
    summary: str | None = None
    description: str | None = None
    employment_type: str | None = Field(default=None, max_length=40)
    image_key: str | None = Field(default=None, max_length=60)
    status: Literal["draft", "open", "closed", "archived"] = "draft"
    closing_date: date | None = None
    criteria: list[CriterionRequest] = Field(default_factory=list)

    @model_validator(mode="after")
    def scoring_criteria_are_fixed(self):
        if not self.criteria:
            return self
        expected = {
            criterion_key(label): weight
            for label, weight in FIXED_SCORING_CRITERIA
        }
        expected_types = {
            criterion_key(label): criterion_type
            for label, criterion_type in FIXED_CRITERION_TYPES.items()
        }
        supplied = {}
        for criterion in self.criteria:
            key = criterion_key(criterion.label)
            if key in supplied or key not in expected:
                raise ValueError("Screening criteria are fixed and cannot be changed")
            if abs(criterion.weight - expected[key]) > 0.001:
                raise ValueError("Screening criteria weights are fixed and cannot be changed")
            if (
                criterion.criterion_type != expected_types[key]
                or criterion.is_mandatory
            ):
                raise ValueError("Screening criterion behavior is fixed and cannot be changed")
            supplied[key] = criterion.weight
        if set(supplied) != set(expected):
            raise ValueError("All six fixed screening criteria are required")
        if self.status == "open" and not any(
            criterion.is_applicable for criterion in self.criteria
        ):
            raise ValueError("An open vacancy needs at least one applicable criterion")
        return self


class VacancyResponse(APIModel):
    id: str
    title: str
    category: str = "General"
    cat: str = "General"
    summary: str | None = None
    description: str | None = None
    employment_type: str | None = None
    type: str | None = None
    image_key: str | None = None
    img: str | None = None
    status: str
    closing_date: date | None = None
    closes: str | None = None
    applicants: int = 0
    criteria: list[CriterionResponse] = Field(default_factory=list)
    created_at: datetime | None = None


class ApplicationDecisionRequest(BaseModel):
    decision: Literal["shortlist", "hold", "not_shortlisted"]
    note: str | None = Field(default=None, max_length=5000)


class CriterionScoreResponse(APIModel):
    criterion_id: str
    label: str
    criterion_type: str
    matched: bool
    score: float
    weight: float
    is_applicable: bool = True
    explanation: str
    evidence: str | None = None


class ApplicationResponse(APIModel):
    id: str
    vacancy_id: str
    vacancyId: str | None = None
    vacancy_title: str | None = None
    legacy_vacancy_id: int | None = None
    applicant_id: str
    name: str
    email: str | None = None
    phone: str | None = None
    district: str | None = None
    note: str | None = None
    cover_note: str | None = None
    files: list[str] = Field(default_factory=list)
    extraction_status: str | None = None
    ext: str | None = None
    score: float | None = None
    status: int = 0
    status_label: str = "Received"
    decision: str = "Undecided"
    decided_by: str | None = None
    decidedBy: str | None = None
    created_at: datetime | None = None
    createdAt: str | None = None
    scores: list[float] | None = None
    criterion_scores: list[CriterionScoreResponse] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


class AuditResponse(BaseModel):
    id: int
    actor: str = "System"
    action: str
    item: str | None = None
    entity_type: str | None = None
    entity_id: str | None = None
    metadata: dict | None = None
    created_at: datetime | None = None
    row: list[str] = Field(default_factory=list)


class ReportResponse(BaseModel):
    format: Literal["csv", "pdf"]
    filename: str
    download_url: str


class PasswordResetRequest(BaseModel):
    email: str = Field(min_length=3, max_length=320)


class PasswordResetConfirm(BaseModel):
    token: str = Field(min_length=32, max_length=500)
    password: str = Field(min_length=8, max_length=200)
    password_confirmation: str = Field(min_length=8, max_length=200)

    @model_validator(mode="after")
    def passwords_match(self):
        if self.password != self.password_confirmation:
            raise ValueError("Password confirmation does not match")
        if len(self.password) < 8:
            raise ValueError("Password must be at least 8 characters")
        if not any(ch.isupper() for ch in self.password) or not any(ch.isdigit() for ch in self.password):
            raise ValueError("Password must include one uppercase letter and one number")
        return self


class NotificationResponse(APIModel):
    id: str
    category: str
    title: str
    message: str
    is_read: bool
    created_at: datetime
>>>>>>> d3a810bdf67d15b39d9f2ae7ae9ffa0d036237b2
