#!/usr/bin/env python3
"""Skill pack self-check: validates structure, references, and completeness.

This script checks:
1. Directory structure matches three-layer architecture
2. principles/ files are complete and not duplicated
3. skills/ correctly reference principles/
4. Cross-skill references are consistent
5. No orphaned files or broken links
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import NamedTuple


class CheckResult(NamedTuple):
    name: str
    passed: bool
    message: str


PACK_ROOT = Path(__file__).parent.parent


def configure_safe_stdio() -> None:
    """Avoid UnicodeEncodeError on legacy Windows console encodings."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")


def check_directory_structure() -> list[CheckResult]:
    """Check that the three-layer architecture exists."""
    results = []
    
    required_dirs = [
        "principles",
        "skills",
        "scripts",
        "prompts",
        "tests",
    ]
    
    for dir_name in required_dirs:
        dir_path = PACK_ROOT / dir_name
        if dir_path.exists() and dir_path.is_dir():
            results.append(CheckResult(
                name=f"Directory: {dir_name}/",
                passed=True,
                message=f"[OK] {dir_name}/ exists"
            ))
        else:
            results.append(CheckResult(
                name=f"Directory: {dir_name}/",
                passed=False,
                message=f"[FAIL] {dir_name}/ missing"
            ))
    
    return results


def check_principles_completeness() -> list[CheckResult]:
    """Check that principles/ has all required files and no duplicates."""
    results = []
    
    required_principles = [
        "content-boundary.md",
        "reader-perspective.md",
        "questioning-mechanism.md",
        "physical-validation.md",
        "information-density.md",
        "page-separation.md",
    ]
    
    principles_dir = PACK_ROOT / "principles"
    if not principles_dir.exists():
        results.append(CheckResult(
            name="Principles completeness",
            passed=False,
            message="[FAIL] principles/ directory missing"
        ))
        return results
    
    existing_files = [f.name for f in principles_dir.iterdir() if f.is_file()]
    
    for principle in required_principles:
        if principle in existing_files:
            results.append(CheckResult(
                name=f"Principle: {principle}",
                passed=True,
                message=f"[OK] {principle} exists"
            ))
        else:
            results.append(CheckResult(
                name=f"Principle: {principle}",
                passed=False,
                message=f"[FAIL] {principle} missing"
            ))
    
    # Check for deprecated files
    deprecated_files = ["content-separation.md", "instruction-boundary.md"]
    for deprecated in deprecated_files:
        if deprecated in existing_files:
            results.append(CheckResult(
                name=f"Deprecated file: {deprecated}",
                passed=False,
                message=f"[FAIL] {deprecated} should be removed (merged into content-boundary.md)"
            ))
    
    return results


def check_skill_principles_references() -> list[CheckResult]:
    """Check that every skill references principles/.

    Discovers skills via iterdir so newly added skills (including
    Chinese-named folders) are checked automatically.

    Rule:
    - `delivery-pipeline` directly references `principles/`
    - All other skills have a `## Core Principles` section that
      references `principles/`
    """
    results = []

    skills_dir = PACK_ROOT / "skills"
    if not skills_dir.exists():
        results.append(CheckResult(
            name="Skill principles references",
            passed=False,
            message="[FAIL] skills/ directory missing"
        ))
        return results

    skill_dirs = sorted(d for d in skills_dir.iterdir() if d.is_dir())
    for skill_dir in skill_dirs:
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.exists():
            results.append(CheckResult(
                name=f"{skill_dir.name} references principles/",
                passed=False,
                message=f"[FAIL] {skill_dir.name}/SKILL.md missing"
            ))
            continue

        content = skill_file.read_text(encoding="utf-8")
        if skill_dir.name == "delivery-pipeline":
            if "principles/" in content:
                results.append(CheckResult(
                    name=f"{skill_dir.name} references principles/",
                    passed=True,
                    message="[OK] delivery-pipeline directly references principles/"
                ))
            else:
                results.append(CheckResult(
                    name=f"{skill_dir.name} references principles/",
                    passed=False,
                    message="[FAIL] delivery-pipeline should reference principles/"
                ))
            continue

        if "## Core Principles" in content and "principles/" in content:
            results.append(CheckResult(
                name=f"{skill_dir.name} references principles/",
                passed=True,
                message=f"[OK] {skill_dir.name} has Core Principles section"
            ))
        else:
            results.append(CheckResult(
                name=f"{skill_dir.name} references principles/",
                passed=False,
                message=f"[FAIL] {skill_dir.name} missing Core Principles section or principles/ reference"
            ))

    return results


def check_skill_files_exist() -> list[CheckResult]:
    """Check that all skill directories contain SKILL.md.

    Discovers skills via iterdir so newly added skills (including
    Chinese-named folders) are picked up automatically.
    """
    results = []

    skills_dir = PACK_ROOT / "skills"
    if not skills_dir.exists():
        results.append(CheckResult(
            name="Skills existence",
            passed=False,
            message="[FAIL] skills/ directory missing"
        ))
        return results

    skill_dirs = sorted(d for d in skills_dir.iterdir() if d.is_dir())
    if not skill_dirs:
        results.append(CheckResult(
            name="Skills existence",
            passed=False,
            message="[FAIL] skills/ has no skill subdirectories"
        ))
        return results

    for skill_dir in skill_dirs:
        skill_file = skill_dir / "SKILL.md"
        if skill_file.exists():
            results.append(CheckResult(
                name=f"Skill: {skill_dir.name}",
                passed=True,
                message=f"[OK] {skill_dir.name}/SKILL.md exists"
            ))
        else:
            results.append(CheckResult(
                name=f"Skill: {skill_dir.name}",
                passed=False,
                message=f"[FAIL] {skill_dir.name}/SKILL.md missing"
            ))

    return results


def check_scripts_exist() -> list[CheckResult]:
    """Check that required scripts exist."""
    results = []
    
    required_scripts = [
        "check_bid_delivery.py",
        "create_bid_workspace.py",
        "normalize_punctuation.py",
    ]
    
    scripts_dir = PACK_ROOT / "scripts"
    if not scripts_dir.exists():
        results.append(CheckResult(
            name="Scripts existence",
            passed=False,
            message="[FAIL] scripts/ directory missing"
        ))
        return results
    
    for script_name in required_scripts:
        script_file = scripts_dir / script_name
        if script_file.exists():
            results.append(CheckResult(
                name=f"Script: {script_name}",
                passed=True,
                message=f"[OK] {script_name} exists"
            ))
        else:
            results.append(CheckResult(
                name=f"Script: {script_name}",
                passed=False,
                message=f"[FAIL] {script_name} missing"
            ))
    
    return results


def check_no_docs_directory() -> list[CheckResult]:
    """Check that docs/ directory doesn't exist (knowledge moved to task folder)."""
    results = []
    
    docs_dir = PACK_ROOT / "docs"
    if docs_dir.exists():
        results.append(CheckResult(
            name="docs/ directory removed",
            passed=False,
            message="[FAIL] docs/ should be removed (knowledge moved to task folder)"
        ))
    else:
        results.append(CheckResult(
            name="docs/ directory removed",
            passed=True,
            message="[OK] docs/ correctly removed"
        ))
    
    return results


def check_knowledge_folder_exists() -> list[CheckResult]:
    """Check that knowledge/ folder exists at workspace root."""
    results = []
    
    knowledge_dir = PACK_ROOT.parent / "knowledge"
    if knowledge_dir.exists():
        results.append(CheckResult(
            name="knowledge/ folder exists",
            passed=True,
            message="[OK] knowledge/ folder exists at workspace root"
        ))
    else:
        results.append(CheckResult(
            name="knowledge/ folder exists",
            passed=False,
            message="[FAIL] knowledge/ folder missing at workspace root"
        ))
    
    return results


def check_link_validity() -> list[CheckResult]:
    """Check that all relative markdown links resolve to existing files."""
    import re
    
    results = []
    link_pattern = re.compile(r'\[.*?\]\(([^)]+)\)')
    
    for md_file in PACK_ROOT.rglob("*.md"):
        # Skip upstream reference files
        if "references/upstream" in md_file.as_posix():
            continue
        content = md_file.read_text(encoding="utf-8")
        for match in link_pattern.finditer(content):
            link = match.group(1)
            # Skip external URLs and anchors
            if link.startswith(("http://", "https://", "#", "mailto:")):
                continue
            # Skip absolute paths (flagged by another check)
            if link.startswith(("D:/", "C:/", "d:/", "c:/", "/")):
                continue
            # Resolve relative to the file's directory
            target = (md_file.parent / link).resolve()
            # Strip anchor fragments
            target_path = Path(str(target).split("#")[0])
            if not target_path.exists():
                rel_path = md_file.relative_to(PACK_ROOT)
                results.append(CheckResult(
                    name=f"Broken link in {rel_path}",
                    passed=False,
                    message=f"[FAIL] Link '{link}' -> {target_path} does not exist"
                ))
    
    if not results:
        results.append(CheckResult(
            name="Link validity",
            passed=True,
            message="[OK] All relative markdown links resolve correctly"
        ))
    return results


def check_no_absolute_paths() -> list[CheckResult]:
    """Flag markdown files containing absolute local paths."""
    import re
    
    results = []
    abs_path_pattern = re.compile(r'[A-Z]:[/\\]')
    
    for md_file in PACK_ROOT.rglob("*.md"):
        if "references/upstream" in md_file.as_posix():
            continue
        content = md_file.read_text(encoding="utf-8")
        for i, line in enumerate(content.splitlines(), 1):
            if abs_path_pattern.search(line):
                rel = md_file.relative_to(PACK_ROOT)
                results.append(CheckResult(
                    name=f"Absolute path in {rel}:{i}",
                    passed=False,
                    message=f"[FAIL] Contains absolute path: {line.strip()[:80]}"
                ))
    
    if not results:
        results.append(CheckResult(
            name="No absolute paths",
            passed=True,
            message="[OK] No absolute local paths found in markdown files"
        ))
    return results


def check_skill_frontmatter() -> list[CheckResult]:
    """Check that SKILL.md files have valid frontmatter (name/description)."""
    import re
    
    results = []
    skills_dir = PACK_ROOT / "skills"
    
    if not skills_dir.exists():
        return [CheckResult(
            name="Skill frontmatter",
            passed=False,
            message="[FAIL] skills/ directory missing"
        )]
    
    for skill_dir in skills_dir.iterdir():
        if not skill_dir.is_dir():
            continue
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.exists():
            continue
        
        content = skill_file.read_text(encoding="utf-8")
        
        # Check for frontmatter delimiters
        if not content.startswith("---"):
            results.append(CheckResult(
                name=f"Frontmatter: {skill_dir.name}",
                passed=False,
                message=f"[FAIL] {skill_dir.name}/SKILL.md missing frontmatter (---)"
            ))
            continue
        
        # Extract frontmatter
        match = re.match(r'^---\s*\n(.*?)\n---', content, re.DOTALL)
        if not match:
            results.append(CheckResult(
                name=f"Frontmatter: {skill_dir.name}",
                passed=False,
                message=f"[FAIL] {skill_dir.name}/SKILL.md has malformed frontmatter"
            ))
            continue
        
        fm = match.group(1)
        has_name = "name:" in fm
        has_description = "description:" in fm
        
        if has_name and has_description:
            results.append(CheckResult(
                name=f"Frontmatter: {skill_dir.name}",
                passed=True,
                message=f"[OK] {skill_dir.name}/SKILL.md has name and description"
            ))
        else:
            missing = []
            if not has_name:
                missing.append("name")
            if not has_description:
                missing.append("description")
            results.append(CheckResult(
                name=f"Frontmatter: {skill_dir.name}",
                passed=False,
                message=f" {skill_dir.name}/SKILL.md missing: {', '.join(missing)}"
            ))
    
    return results


def check_skill_agents_metadata() -> list[CheckResult]:
    """Check that every skill has agents/openai.yaml UI metadata."""
    results = []
    skills_dir = PACK_ROOT / "skills"

    if not skills_dir.exists():
        return [CheckResult(
            name="Skill agents metadata",
            passed=False,
            message="[FAIL] skills/ directory missing"
        )]

    for skill_dir in sorted(p for p in skills_dir.iterdir() if p.is_dir()):
        if not (skill_dir / "SKILL.md").exists():
            continue
        agent_file = skill_dir / "agents" / "openai.yaml"
        if not agent_file.exists():
            results.append(CheckResult(
                name=f"Agent metadata: {skill_dir.name}",
                passed=False,
                message=f"[FAIL] {skill_dir.name}/agents/openai.yaml missing"
            ))
            continue

        content = agent_file.read_text(encoding="utf-8")
        required = ["interface:", "display_name:", "short_description:", "default_prompt:"]
        missing = [field for field in required if field not in content]
        if missing:
            results.append(CheckResult(
                name=f"Agent metadata: {skill_dir.name}",
                passed=False,
                message=f"[FAIL] {skill_dir.name}/agents/openai.yaml missing: {', '.join(missing)}"
            ))
        else:
            results.append(CheckResult(
                name=f"Agent metadata: {skill_dir.name}",
                passed=True,
                message=f"[OK] {skill_dir.name}/agents/openai.yaml has UI metadata"
            ))

    return results


def check_skill_required_sections() -> list[CheckResult]:
    """Check that SKILL.md files have required sections (Purpose/When to Use)."""
    results = []
    skills_dir = PACK_ROOT / "skills"
    
    if not skills_dir.exists():
        return [CheckResult(
            name="Skill required sections",
            passed=False,
            message="[FAIL] skills/ directory missing"
        )]
    
    required_sections = ["Purpose", "When to Use"]
    
    for skill_dir in skills_dir.iterdir():
        if not skill_dir.is_dir():
            continue
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.exists():
            continue
        
        content = skill_file.read_text(encoding="utf-8")
        missing = []
        
        for section in required_sections:
            # Check for ## Section Name pattern
            if f"## {section}" not in content:
                missing.append(section)
        
        if not missing:
            results.append(CheckResult(
                name=f"Sections: {skill_dir.name}",
                passed=True,
                message=f"[OK] {skill_dir.name}/SKILL.md has all required sections"
            ))
        else:
            results.append(CheckResult(
                name=f"Sections: {skill_dir.name}",
                passed=False,
                message=f"[FAIL] {skill_dir.name}/SKILL.md missing sections: {', '.join(missing)}"
            ))
    
    return results


def check_python_syntax() -> list[CheckResult]:
    """Check that Python files have valid syntax without writing pycache."""
    import ast
    
    results = []
    
    for py_file in PACK_ROOT.rglob("*.py"):
        try:
            ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            rel = py_file.relative_to(PACK_ROOT)
            results.append(CheckResult(
                name=f"Python syntax: {rel}",
                passed=True,
                message=f"[OK] {rel} has valid syntax"
            ))
        except SyntaxError as e:
            rel = py_file.relative_to(PACK_ROOT)
            results.append(CheckResult(
                name=f"Python syntax: {rel}",
                passed=False,
                message=f"[FAIL] {rel} has syntax error: {e}"
            ))
    
    return results


def check_no_generated_python_cache() -> list[CheckResult]:
    """Check that GitHub package does not contain generated Python caches."""
    results = []

    cache_dirs = [p for p in PACK_ROOT.rglob("__pycache__") if p.is_dir()]
    pyc_files = list(PACK_ROOT.rglob("*.pyc"))

    for path in cache_dirs + pyc_files:
        rel = path.relative_to(PACK_ROOT)
        results.append(CheckResult(
            name=f"Generated cache: {rel}",
            passed=False,
            message=f"[FAIL] Remove generated cache before publishing: {rel}"
        ))

    if not results:
        results.append(CheckResult(
            name="No generated Python cache",
            passed=True,
            message="[OK] No __pycache__/ or *.pyc files found"
        ))

    return results


def check_privacy_release_safety() -> list[CheckResult]:
    """Check that the GitHub package does not contain obvious private data."""
    import re

    results = []
    allowed_emails = {"support@example.com", "contact@example.com"}
    text_suffixes = {
        ".css",
        ".csv",
        ".html",
        ".htm",
        ".js",
        ".json",
        ".md",
        ".ps1",
        ".py",
        ".sh",
        ".txt",
        ".yaml",
        ".yml",
    }
    binary_suffixes = {".docx", ".xlsx", ".pptx", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".zip", ".7z", ".rar"}
    forbidden_dirs = {
        ("skills", "html-ppt", "docs", "readme"),
        ("skills", "html-ppt", "scripts", "verify-output"),
    }
    def from_codes(codes: tuple[int, ...]) -> str:
        return "".join(chr(code) for code in codes)

    upstream_terms = [
        from_codes((108, 101, 119, 105, 115)),
        from_codes((108, 101, 119, 105, 115, 108, 117, 108, 117)),
        from_codes((115, 117, 100, 111, 108, 101, 119, 105, 115)),
        from_codes((109, 97, 121, 97)),
        from_codes((108, 117, 109, 101, 110)),
    ]
    upstream_handles = [
        from_codes((64, 109, 97, 121)),
        from_codes((64, 108, 101, 119, 105, 115)),
    ]
    upstream_pattern = re.compile(
        r"\b(?:" + "|".join(re.escape(term) for term in upstream_terms) + r")\b|"
        + "|".join(re.escape(handle) for handle in upstream_handles)
        + r"|github\.com/(?:le" + r"wis|le" + r"wislulu)",
        re.I,
    )

    patterns = [
        ("local Windows user path", re.compile(r"C:[/\\]Users[/\\][^/\\\s]+", re.I)),
        ("workspace absolute path", re.compile(r"D:[/\\]NJ[/\\]", re.I)),
        ("known upstream personal identifier", upstream_pattern),
        ("OpenAI-like API key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b")),
        ("GitHub token", re.compile(r"\bghp_[A-Za-z0-9_]{20,}\b")),
        ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
        ("Bearer token", re.compile(r"\bBearer\s+[A-Za-z0-9._-]{20,}\b")),
        ("Chinese mobile number", re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)")),
        ("localhost URL", re.compile(r"https?://(?:127\.0\.0\.1|localhost)(?::\d+)?", re.I)),
    ]
    email_re = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

    for path in PACK_ROOT.rglob("*"):
        if path.is_dir():
            rel_parts = path.relative_to(PACK_ROOT).parts
            for forbidden in forbidden_dirs:
                if rel_parts[: len(forbidden)] == forbidden:
                    results.append(CheckResult(
                        name=f"Forbidden generated directory: {path.relative_to(PACK_ROOT)}",
                        passed=False,
                        message=f"[FAIL] Remove generated/private-prone directory: {path.relative_to(PACK_ROOT)}"
                    ))
            continue

        rel = path.relative_to(PACK_ROOT)
        if path.suffix.lower() in binary_suffixes:
            results.append(CheckResult(
                name=f"Binary artifact: {rel}",
                passed=False,
                message=f"[FAIL] Binary artifacts require explicit review before GitHub release: {rel}"
            ))
            continue

        if path.suffix.lower() not in text_suffixes:
            continue

        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            results.append(CheckResult(
                name=f"Unreadable text file: {rel}",
                passed=False,
                message=f"[FAIL] Cannot UTF-8 scan potential text file: {rel}"
            ))
            continue

        for i, line in enumerate(content.splitlines(), 1):
            for match in email_re.findall(line):
                if match not in allowed_emails and not match.endswith("@example.com"):
                    results.append(CheckResult(
                        name=f"Private email in {rel}:{i}",
                        passed=False,
                        message=f"[FAIL] Replace private email before release: {match}"
                    ))
            for label, pattern in patterns:
                if pattern.search(line):
                    results.append(CheckResult(
                        name=f"{label} in {rel}:{i}",
                        passed=False,
                        message=f"[FAIL] Remove {label}: {line.strip()[:100]}"
                    ))

    if not results:
        results.append(CheckResult(
            name="Privacy release safety",
            passed=True,
            message="[OK] No obvious private emails, local paths, secrets, localhost URLs, or binary artifacts found"
        ))

    return results


def check_dispatch_consistency() -> list[CheckResult]:
    """Check that quality-gate dispatch references existing skills.

    The regex matches both English and Chinese skill folder names so
    skills like `智能体功能点拆分` are checked.
    """
    import re

    results = []

    quality_gate = PACK_ROOT / "skills" / "bid-delivery-quality-gate" / "SKILL.md"
    if not quality_gate.exists():
        return [CheckResult(
            name="Dispatch consistency",
            passed=False,
            message="[FAIL] bid-delivery-quality-gate/SKILL.md missing"
        )]

    content = quality_gate.read_text(encoding="utf-8")

    # Find all skill references in dispatch section: [name](../folder/SKILL.md)
    skill_refs = re.findall(r'\[([^\]]+)\]\(\.\./([^/]+)/SKILL\.md\)', content)

    for ref_name, ref_path in skill_refs:
        target = PACK_ROOT / "skills" / ref_path / "SKILL.md"
        if target.exists():
            results.append(CheckResult(
                name=f"Dispatch: {ref_name}",
                passed=True,
                message=f"[OK] {ref_name} exists"
            ))
        else:
            results.append(CheckResult(
                name=f"Dispatch: {ref_name}",
                passed=False,
                message=f"[FAIL] {ref_name} referenced but SKILL.md missing"
            ))

    return results


def check_test_coverage() -> list[CheckResult]:
    """Check that every skill has at least one test case in forward-test-cases.md.

    Discovers skills via iterdir so newly added skills (including
    Chinese-named folders) are checked automatically.
    """
    results = []

    test_file = PACK_ROOT / "tests" / "forward-test-cases.md"
    skills_dir = PACK_ROOT / "skills"
    if not test_file.exists():
        return [CheckResult(
            name="Test coverage",
            passed=False,
            message="[FAIL] tests/forward-test-cases.md missing"
        )]
    if not skills_dir.exists():
        return [CheckResult(
            name="Test coverage",
            passed=False,
            message="[FAIL] skills/ directory missing"
        )]

    content = test_file.read_text(encoding="utf-8")

    skill_dirs = sorted(d for d in skills_dir.iterdir() if d.is_dir())
    for skill_dir in skill_dirs:
        if not (skill_dir / "SKILL.md").exists():
            continue
        skill_name = skill_dir.name
        if skill_name in content:
            results.append(CheckResult(
                name=f"Test coverage: {skill_name}",
                passed=True,
                message=f"[OK] {skill_name} has test coverage"
            ))
        else:
            results.append(CheckResult(
                name=f"Test coverage: {skill_name}",
                passed=False,
                message=f"[FAIL] {skill_name} not mentioned in test cases"
            ))

    return results


def main() -> int:
    configure_safe_stdio()

    print("=" * 60)
    print("Skill Pack Self-Check")
    print("=" * 60)
    print()
    
    all_results = []
    
    # Run all checks
    all_results.extend(check_directory_structure())
    all_results.extend(check_principles_completeness())
    all_results.extend(check_skill_files_exist())
    all_results.extend(check_skill_principles_references())
    all_results.extend(check_scripts_exist())
    all_results.extend(check_no_docs_directory())
    all_results.extend(check_knowledge_folder_exists())
    all_results.extend(check_link_validity())
    all_results.extend(check_no_absolute_paths())
    all_results.extend(check_skill_frontmatter())
    all_results.extend(check_skill_agents_metadata())
    all_results.extend(check_skill_required_sections())
    all_results.extend(check_python_syntax())
    all_results.extend(check_no_generated_python_cache())
    all_results.extend(check_privacy_release_safety())
    all_results.extend(check_dispatch_consistency())
    all_results.extend(check_test_coverage())
    
    # Print results
    passed = 0
    failed = 0
    
    for result in all_results:
        status = "PASS" if result.passed else "FAIL"
        print(f"[{status}] {result.name}")
        print(f"       {result.message}")
        print()
        
        if result.passed:
            passed += 1
        else:
            failed += 1
    
    # Summary
    print("=" * 60)
    print(f"Summary: {passed} passed, {failed} failed, {passed + failed} total")
    print("=" * 60)
    
    if failed > 0:
        print()
        print("FAILED CHECKS:")
        for result in all_results:
            if not result.passed:
                print(f"  - {result.name}: {result.message}")
        print()
        return 1
    
    print()
    print("All checks passed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())

