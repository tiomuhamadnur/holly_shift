"""Declarative specs and result dataclasses for Excel imports (FR-IMP-01, -03)."""
from dataclasses import dataclass, field
from typing import Any

DEFAULT_MAX_IMPORT_ROWS = 5000
DEFAULT_MAX_IMPORT_ERRORS = 500
TEMPLATE_VERSION_SHEET = "Petunjuk"
TEMPLATE_VERSION_LABEL_CELL = "A2"
TEMPLATE_VERSION_VALUE_CELL = "B2"


@dataclass(frozen=True)
class ColumnSpec:
    name: str
    required: bool = False
    choices: tuple[str, ...] = ()
    example: Any = ""
    description: str = ""

    @property
    def header(self) -> str:
        return f"{self.name}*" if self.required else self.name


@dataclass(frozen=True)
class SheetSpec:
    name: str
    columns: tuple[ColumnSpec, ...]

    @property
    def required_names(self) -> tuple[str, ...]:
        return tuple(col.name for col in self.columns if col.required)


@dataclass(frozen=True)
class TemplateSpec:
    key: str
    title: str
    version: str
    sheets: tuple[SheetSpec, ...]


@dataclass(frozen=True)
class ImportErrorItem:
    sheet: str
    row: int
    column: str
    value: Any
    reason: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "sheet": self.sheet,
            "row": self.row,
            "column": self.column,
            "value": "" if self.value is None else str(self.value),
            "reason": self.reason,
        }


@dataclass
class ImportResult:
    ok: bool
    template_key: str
    template_version: str
    counts: dict[str, int] = field(default_factory=dict)
    errors: list[ImportErrorItem] = field(default_factory=list)
    committed: bool = False

    @property
    def total_rows(self) -> int:
        return sum(self.counts.values())
