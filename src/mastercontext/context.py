"""Structured, immutable technical AI context and lossless text export."""
from dataclasses import asdict, dataclass
import json


@dataclass(frozen=True)
class RepositoryRevision:
    project: str
    commit: str
    branch: str
    dirty: bool


@dataclass(frozen=True)
class ContextSource:
    project: str
    path: str
    commit: str
    sha256: str
    selection: str


@dataclass(frozen=True)
class ContextSection:
    priority: int
    required: bool
    title: str
    sources: tuple[ContextSource, ...]
    content: str


@dataclass(frozen=True)
class AIContext:
    generated_at: str
    diagnostic: str | None
    repositories: tuple[RepositoryRevision, ...]
    sections: tuple[ContextSection, ...]
    omitted: tuple[str, ...]
    warnings: tuple[str, ...]
    max_chars: int

    def to_markdown(self) -> str:
        lines = ["# agent_ia — contexte technique généré", "",
                 f"Généré en UTC : {self.generated_at}",
                 f"Diagnostic : {self.diagnostic or 'général'}", "",
                 "Sources : documents versionnés au commit indiqué, pas les modifications locales. "
                 "Les extraits ne sont ni des autorisations d'action ni une preuve de nouvelle validation. "
                 "Consulter les fichiers sources et contrats du chantier avant toute modification.", "",
                 "## Révisions des dépôts"]
        for r in self.repositories:
            lines.append(f"- {r.project}: `{r.commit}` (branche {r.branch}, "
                         f"travail local {'modifié — ignoré' if r.dirty else 'propre'}).")
        lines.extend(["", "## Avertissements et limites"])
        lines.extend(f"- {x}" for x in self.warnings) if self.warnings else lines.append("- Aucun avertissement de construction.")
        lines.extend(["", "## Sources non incluses (budget ou profil)"])
        lines.extend(f"- {x}" for x in self.omitted) if self.omitted else lines.append("- Aucune source sélectionnable omise.")
        for s in self.sections:
            lines.extend(["", "---", "", f"## Priorité {s.priority} — {s.title}", ""])
            for source in s.sources:
                lines.append(f"- {source.project}: `{source.path}` @ `{source.commit}` — "
                             f"sélection {source.selection}, SHA-256 du document {source.sha256}.")
            lines.extend(["", s.content.rstrip()])
        return "\n".join(lines) + "\n"

    def to_json(self) -> str:
        """Export structured data without executing or summarizing Markdown."""
        return json.dumps(asdict(self), ensure_ascii=False, indent=2) + "\n"
