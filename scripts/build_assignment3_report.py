#!/usr/bin/env python3
"""Build the Assignment 03 report and its evidence appendix from captured runs."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
EVIDENCE = DOCS / "evidence" / "assignment3"
PDF_PATH = DOCS / "Assignment-03-report.pdf"
SUMMARY_PATH = ROOT / "eval" / "results" / "assignment3-summary.json"

INK = colors.HexColor("#172235")
BLUE = colors.HexColor("#234D78")
PALE = colors.HexColor("#EAF1F7")
GRID = colors.HexColor("#CAD4DF")
MUTED = colors.HexColor("#586678")
AMBER = colors.HexColor("#FFF4D6")
GREEN = colors.HexColor("#E7F4EB")
RED = colors.HexColor("#FBE9E7")


def styles():
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "TitleCustom", parent=base["Title"], fontName="Helvetica-Bold",
            fontSize=24, leading=29, textColor=INK, alignment=TA_CENTER,
            spaceAfter=8,
        ),
        "subtitle": ParagraphStyle(
            "SubtitleCustom", parent=base["Normal"], fontName="Helvetica",
            fontSize=11, leading=15, textColor=MUTED, alignment=TA_CENTER,
            spaceAfter=7,
        ),
        "h1": ParagraphStyle(
            "H1Custom", parent=base["Heading1"], fontName="Helvetica-Bold",
            fontSize=16, leading=19, textColor=BLUE, spaceBefore=2, spaceAfter=7,
        ),
        "h2": ParagraphStyle(
            "H2Custom", parent=base["Heading2"], fontName="Helvetica-Bold",
            fontSize=10.5, leading=13, textColor=INK, spaceBefore=5, spaceAfter=3,
        ),
        "body": ParagraphStyle(
            "BodyCustom", parent=base["BodyText"], fontName="Helvetica",
            fontSize=8.35, leading=11.2, textColor=INK, spaceAfter=4,
        ),
        "small": ParagraphStyle(
            "SmallCustom", parent=base["BodyText"], fontName="Helvetica",
            fontSize=7.25, leading=9.2, textColor=INK, spaceAfter=2,
        ),
        "tiny": ParagraphStyle(
            "TinyCustom", parent=base["BodyText"], fontName="Helvetica",
            fontSize=6.45, leading=8, textColor=INK, spaceAfter=1,
        ),
        "cell": ParagraphStyle(
            "CellCustom", parent=base["BodyText"], fontName="Helvetica",
            fontSize=6.9, leading=8.45, textColor=INK, spaceAfter=0,
        ),
        "cellbold": ParagraphStyle(
            "CellBoldCustom", parent=base["BodyText"], fontName="Helvetica-Bold",
            fontSize=6.9, leading=8.45, textColor=INK, spaceAfter=0,
        ),
        "note": ParagraphStyle(
            "NoteCustom", parent=base["BodyText"], fontName="Helvetica",
            fontSize=7.5, leading=9.5, textColor=INK, leftIndent=7,
            rightIndent=7, spaceBefore=2, spaceAfter=3,
        ),
        "caption": ParagraphStyle(
            "CaptionCustom", parent=base["BodyText"], fontName="Helvetica",
            fontSize=8, leading=10, textColor=MUTED, alignment=TA_CENTER,
        ),
        "covermeta": ParagraphStyle(
            "CoverMeta", parent=base["BodyText"], fontName="Helvetica",
            fontSize=11, leading=16, textColor=INK, alignment=TA_CENTER,
        ),
    }


S = styles()


def p(text: str, style: str = "body") -> Paragraph:
    return Paragraph(text, S[style])


def table(rows, widths, header=True, font="cell", row_bgs=None, repeat=1):
    converted = []
    for ri, row in enumerate(rows):
        converted.append([
            item if isinstance(item, (Paragraph, Image)) else p(str(item), "cellbold" if header and ri == 0 else font)
            for item in row
        ])
    t = Table(converted, colWidths=widths, repeatRows=repeat if header else 0, hAlign="LEFT")
    commands = [
        ("GRID", (0, 0), (-1, -1), 0.35, GRID),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]
    if header:
        commands.extend([
            ("BACKGROUND", (0, 0), (-1, 0), PALE),
            ("TEXTCOLOR", (0, 0), (-1, 0), BLUE),
        ])
    if row_bgs:
        for row_index, background in row_bgs.items():
            commands.append(("BACKGROUND", (0, row_index), (-1, row_index), background))
    t.setStyle(TableStyle(commands))
    return t


def note(text: str, color=PALE):
    t = Table([[p(text, "note")]], colWidths=[174 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color),
        ("BOX", (0, 0), (-1, -1), 0.45, GRID),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return t


def header_footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    canvas.setStrokeColor(GRID)
    canvas.setLineWidth(0.5)
    canvas.line(18 * mm, h - 14 * mm, w - 18 * mm, h - 14 * mm)
    canvas.setFont("Helvetica-Bold", 7)
    canvas.setFillColor(BLUE)
    canvas.drawString(18 * mm, h - 11.2 * mm, "RAHBAR  |  ASSIGNMENT 03  |  RAGOPS")
    canvas.setFont("Helvetica", 7)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 9 * mm, "Faizan Ahmed (24I-3145)  |  Jahanzeb Arfan (24P-3079)")
    canvas.drawRightString(w - 18 * mm, 9 * mm, f"{doc.page}")
    canvas.restoreState()


class ReportDoc(BaseDocTemplate):
    def __init__(self, path):
        super().__init__(
            str(path), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
            topMargin=19 * mm, bottomMargin=16 * mm,
            title="RAHBAR - Assignment 03 RAGOps Report",
            author="Faizan Ahmed; Jahanzeb Arfan",
        )
        frame = Frame(
            self.leftMargin, self.bottomMargin, self.width, self.height,
            leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
            id="normal",
        )
        self.addPageTemplates(PageTemplate(id="main", frames=[frame], onPage=header_footer))


def screenshot_page(code: str, caption: str, filename: str):
    path = EVIDENCE / filename
    img = Image(str(path))
    max_w = 174 * mm
    max_h = 116 * mm
    scale = min(max_w / img.imageWidth, max_h / img.imageHeight)
    img.drawWidth = img.imageWidth * scale
    img.drawHeight = img.imageHeight * scale
    return [
        p(f"Appendix {code}", "h1"),
        p(caption, "caption"),
        Spacer(1, 5 * mm),
        img,
        Spacer(1, 3 * mm),
        p(f"Evidence file: docs/evidence/assignment3/{filename}", "tiny"),
        PageBreak(),
    ]


def build_summary():
    data = {
        "metadata": {
            "project": "RAHBAR Assignment 03 RAGOps",
            "date": "2026-11-28",
            "cluster": "Minikube v1.37.0 on Docker Desktop, Kubernetes v1.36.1 client",
            "llm": "llama3.2:3b via Ollama 0.40.18",
            "embedding_model": "nomic-embed-text",
            "provenance": "Values transcribed from captured Kubernetes Job logs, outputs and the copied human-only Job JSON; other raw timestamped Job JSON remains on the cluster PVC.",
        },
        "baseline": {
            "paraphrase_cosine": 0.7746, "unrelated_cosine": 0.5357, "cosine_gap": 0.2389,
            "embedding_seconds_per_text": [0.0458, 0.0690], "embedding_max_difference": 0.0,
            "recall_at_3": [0.95, 0.95], "recall_at_5": [1.0, 1.0],
            "mrr": [0.9625, 0.9625], "noisy_mrr": [0.96, 0.96],
            "ndcg_at_5": [0.9715, 0.9715], "noisy_ndcg_at_5": [0.9693, 0.9693],
            "faithfulness_proxy": [0.65, 0.65], "abstention_correctness": [1.0, 1.0],
            "citation_validity": [1.0, 1.0], "latency_p50_seconds": [15.5027, 13.2613],
            "latency_p95_seconds": [38.1216, 34.6010],
        },
        "candidate_top_k_6": {
            "recall_at_3": [0.95, 0.95], "recall_at_5": [1.0, 1.0],
            "mrr": [0.9625, 0.9625], "ndcg_at_5": [0.9715, 0.9715],
            "faithfulness_proxy": [0.65, 0.65], "abstention_correctness": [1.0, 1.0],
            "citation_validity": [1.0, 1.0], "latency_p50_seconds": [11.5763, 12.7173],
            "latency_p95_seconds": [30.8577, 31.2957], "gate": "pass",
        },
        "negative_control_top_k_1": {
            "recall_at_3": [0.9, 0.9], "recall_at_5": [0.9, 0.9],
            "faithfulness_proxy": [0.7, 0.7], "abstention_correctness": [1.0, 1.0],
            "citation_validity": [1.0, 1.0], "latency_p95_seconds": [15.5386, 15.7648],
            "gate": "fail: recall_at_5 drop 0.10 exceeded 0.02",
        },
        "drift_same_golden": {
            "recall_at_3": [0.4, 0.4], "recall_at_5": [0.4, 0.4], "mrr": [0.4, 0.4],
            "ndcg_at_5": [0.4, 0.4], "faithfulness_proxy": [0.35, 0.35],
            "abstention_correctness": [1.0, 1.0], "citation_validity": [1.0, 1.0],
        },
        "drift_updated_golden": {
            "recall_at_3": [0.9524, 0.9524], "recall_at_5": [1.0, 1.0],
            "mrr": [0.9643, 0.9643], "ndcg_at_5": [0.9729, 0.9729],
            "faithfulness_proxy": [0.6667, 0.6667], "abstention_correctness": [1.0, 1.0],
            "citation_validity": [1.0, 1.0],
        },
        "coverage": {"before_percent": 47.5, "intermediate_percent": 62.5,
                     "after_percent": 100.0, "threshold_percent": 85.0,
                     "live_queries": 40, "coverage_probe_questions_added": 18,
                     "final_job": "coverage-expanded-85",
                     "final_result": "/lake/results/20261128T143231.656748Z-coverage.json",
                     "interpretation": "The final 18 coverage probes were added from the previously uncovered workload themes and evaluated on the same 40-query live workload; this is targeted expansion, not an independent blind test."},
        "one_document_replacement": {
            "status": "Complete", "collection": "rahbar-replacement-demo",
            "initial_version": "2026", "replacement_version": "2027",
            "initial_chunks_embedded": 1, "replacement_chunks_embedded": 1,
            "old_disposition": "archive", "new_disposition": "index",
            "active_document_chunks": 1,
            "source": "User-provided screenshot Screenshot 2026-11-28 195439.png; Jobs replacement-demo-initial and replacement-demo-updated",
            "interpretation": "Synthetic single-document replacement in an isolated collection; verified that the old version is archived and the new version indexed without changing the live collection.",
        },
        "golden_set": {"total_questions": 33, "human_authored_questions": 8,
                       "human_rows_evaluated": True,
                       "note": "The eight user-authored rows were evaluated once against the isolated official-source candidate collection; measured results are reported separately from the synthetic gate runs."},
        "synthetic_question_review": {
            "status": "Complete", "date": "2026-11-28", "rows_reviewed": 8,
            "reviewers": {"FA": ["a1", "a2", "a3", "a4", "a6"],
                          "JA": ["a8", "a10", "a13"]},
            "source": "Group-provided completed review checklist",
        },
        "human_question_evaluation": {
            "job": "human-questions", "status": "Complete", "rows": 8,
            "repeat_count": 1, "gate_checked": False,
            "recall_at_3": 0.3333, "noisy_recall_at_3": 0.4167,
            "recall_at_5": 0.3333, "noisy_recall_at_5": 0.4167,
            "mrr": 0.2500, "noisy_mrr": 0.4167,
            "ndcg_at_5": 0.2718, "noisy_ndcg_at_5": 0.3978,
            "faithfulness_proxy": 0.1667, "abstention_correctness": 1.0,
            "citation_validity": 1.0, "latency_p50_seconds": 52.1187,
            "latency_p95_seconds": 84.6614,
            "source": "Copied Kubernetes Job JSON /lake/results/20261128T125131.171388Z-human-questions.json",
            "interpretation": "Weak answerable-question retrieval and support; both expected abstentions were correct. One run only; no release gate was checked.",
        },
        "human_question_topk10_experiment": {
            "job": "human-questions-topk10", "status": "Complete", "rows": 8,
            "recall_at_5": 0.3333, "noisy_recall_at_5": 0.4167,
            "faithfulness_proxy": 0.1667, "abstention_correctness": 1.0,
            "citation_validity": 1.0, "latency_p50_seconds": [93.0229, 20.9252],
            "latency_p95_seconds": [168.2181, 95.6022],
            "source": "User-provided kubectl logs job/human-questions-topk10; /lake/results/20261128T141952.256629Z-human-questions-topk10.json",
            "interpretation": "Increasing candidate TOP_K from 6 to 10 did not improve human-suite retrieval or faithfulness and increased latency; TOP_K was restored to 6.",
        },
        "official_corpus_candidate_index": {
            "job": "human-corpus-index", "status": "Complete", "documents": 9,
            "manifest_hashes_verified": 9, "chunks_embedded": 877,
            "duration_seconds": 653.5, "collection": "rahbar-candidate",
            "source": "User-provided kubectl logs job/human-corpus-index output",
        },
        "namespace_inventory": {
            "source": "User-provided kubectl -n rahbar get deployments,pods,services,jobs,cronjobs,pvc,configmaps,hpa output",
            "deployments_ready": {"api": "3/3", "api-candidate": "1/1", "redis": "1/1", "ui": "1/1"},
            "pods": {"total": 18, "running_ready": 7, "completed": 7, "error": 4},
            "services": 5, "bound_pvcs": 3, "configmaps": 4,
            "cronjobs": {"ragops-ingest": "active", "reindex": "suspended"},
            "hpa_api": {"current_cpu": "4%", "target_cpu": "70%", "min_replicas": 3, "max_replicas": 8, "replicas": 3},
            "screenshot_received": True,
        },
        "resource_snapshot": {
            "source": "kubectl top pods -n rahbar --containers; kubectl top nodes",
            "pod_samples": {"api": ["3m/76Mi", "4m/81Mi", "4m/80Mi"],
                            "api-candidate": "4m/72Mi", "chroma": "2m/76Mi",
                            "redis": "12m/6Mi", "ui": "1m/2Mi"},
            "node": {"cpu": "315m", "cpu_percent": 2, "memory": "1942Mi", "memory_percent": 25},
            "kind": "point-in-time; not a Job peak",
        },
        "resource_eval_job_snapshot": {
            "job": "resource-eval",
            "pod": "resource-eval-fmxr7",
            "container": "eval",
            "samples": ["7m CPU / 16Mi memory", "1m CPU / 16Mi memory"],
            "source": "kubectl top pod during the running Job; Screenshot 2026-11-28 152440.png",
            "kind": "repeated point-in-time samples; not a peak",
        },
        "resource_eval_job_results": {
            "status": "Complete",
            "duration_minutes": 18,
            "golden": "golden-batch-b.jsonl",
            "endpoint": "api-candidate:8000",
            "recall_at_3": [0.9524, 0.9524],
            "recall_at_5": [1.0, 1.0],
            "mrr": [0.9643, 0.9643],
            "ndcg_at_5": [0.9729, 0.9729],
            "faithfulness_proxy": [0.6667, 0.6667],
            "abstention_correctness": [1.0, 1.0],
            "citation_validity": [1.0, 1.0],
            "latency_p95_seconds": [31.9002, 29.8514],
            "source": "User-provided kubectl logs job/resource-eval output",
        },
        "verification_batch_b": {
            "documents_seen": 15, "indexed": 8, "archived": 2, "quarantined": 5,
            "chunks_embedded": 10, "verification_embeddings": 8,
            "quarantine_reasons": {
                "exact_duplicates": 2, "near_duplicate": 1, "truncated_incomplete": 1,
                "missing_title": 1,
            },
        },
        "incremental_update": {
            "unchanged_batch_a_chunks_embedded": 0,
            "unchanged_batch_a_job": "batch-a-repeat-final",
            "unchanged_batch_a_run": "20261128T131618.016661Z",
            "unchanged_batch_a_verification_embeddings": 0,
            "unchanged_batch_a_duration_seconds": 4.5,
            "deleted_fees_chunks_remaining": 0,
            "restore_2026_chunks_embedded": 3,
        },
        "evidence_gaps": [
            "The batch-a-repeat-final log and terminal screenshot confirm zero chunks embedded and zero verification embeddings.",
            "Full namespace inventory is shown in Appendix F4; the HPA row is near the screenshot's bottom edge, and its full output was also supplied as terminal text.",
            "Appendix F2 records a cluster snapshot; Appendix F5 records the evaluation Job at 7m/16Mi and later 1m/16Mi. These are samples, not a measured peak.",
            "The eight-row human-only run completed against the official-source candidate. It scored recall@5 0.3333 and faithfulness proxy 0.1667; both expected abstentions were correct. This single run was not gated and exposes substantial answer-quality limitations.",
            "Coverage improved but remained below the configured 85 percent target.",
        ],
    }
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return data


def build():
    build_summary()
    story = []
    W = 174 * mm

    # Main report page 1: cover and executive summary.
    story += [Spacer(1, 15 * mm), p("RAHBAR", "title"),
              p("Assignment 03 - RAGOps on Kubernetes", "subtitle"),
              p("Software Construction and Development | CS4032 | Fall 2026", "subtitle"),
              Spacer(1, 7 * mm),
              p("Group members", "h2"),
              table([
                  ["Member", "Roll number", "Assignment 03 contribution"],
                  ["Faizan Ahmed", "24I-3145", "Ran Kubernetes experiments, maintained Assignment 03 changes, fixed the Windows PowerShell runbook and prepared report evidence."],
                  ["Jahanzeb Arfan", "24P-3079", "Contributed the RAHBAR Assignment 02 system and helped run and troubleshoot Kubernetes commands for Assignment 03."],
              ], [33 * mm, 28 * mm, 113 * mm]),
              Spacer(1, 4 * mm),
              p("Executive summary", "h2"),
              p("This work adds a Kubernetes RAGOps loop to the existing RAHBAR system: ingestion verification, incremental index updates, offline evaluation, a gated top-k candidate, per-query trace records, and live query coverage checks. The local Minikube demo ran with Ollama using llama3.2:3b for generation and nomic-embed-text for embeddings. The top-k=6 candidate passed the configured quality gate on the baseline snapshot; the top-k=1 negative control failed recall@5. After Batch B changed the active policy, the old golden labels caused retrieval scores to fall; an updated golden set restored the measured retrieval scores. Coverage progressed from 47.5% to 62.5%, then reached 100% (40/40) after 18 targeted coverage probes were added from uncovered themes; this final figure is not an independent blind-set result. The separate eight-question human suite ran against nine official corpus sources (877 indexed chunks), but scored recall@5 0.3333 and faithfulness proxy 0.1667. Raising TOP_K to 10 did not improve these scores and increased latency. These human-only results were not gate-checked and show the need for retrieval and answer improvements."),
              note("Interpret results with the stated evidence limits: results are transcribed from Kubernetes Job logs, screenshots and the copied human-only Job JSON. Other timestamped Job JSON files remain on the PVC. No numbers are invented to fill missing measurements.", AMBER),
              p("Implementation snapshot", "h2"),
              p("Repository: https://github.com/jahanzeb-niazi/Rahbar (Assignment 03 branch). The serving namespace is rahbar. At capture, the live API Deployment was 3/3 ready; api-candidate was 1/1 ready; Chroma, Redis and UI were Running. See Appendix F1."),
              p("Report date: 28 November 2026. Main report: 8 pages; evidence appendix follows.", "small"),
              PageBreak()]

    # Page 2: lifecycle mapping and A1.
    story += [p("1. RAGOps lifecycle and verification", "h1"),
              p("The implementation follows the paper's paired software and data lifecycles. The indexer is the only vector-store writer; API Deployments read published collections. The mapping below records implementation and remaining evidence gaps.")]
    lifecycle = [
        ["Figure 3 stage", "Implementation and file", "Run evidence / gap"],
        ["Ingest", "Kubernetes Job; eval/ingest_job.py; indexer/pipeline/run.py", "Batch A and Batch B jobs completed."],
        ["Verify", "indexer/pipeline/verified.py: quality, completeness, recency, uniqueness", "Batch B report logged per-document checks and disposition."],
        ["Update data lake", "PVC ragops; raw input, quarantine, archive, reports", "Two exact duplicates, one near duplicate, one truncated file and one missing-title file quarantined."],
        ["Update retrieval sources", "indexer/pipeline/store.py: generation pointer and per-document counts", "Superseded versions archived; 2026 rules restored after 2027 became active."],
        ["Offline testing", "eval/assignment3.py: module, retrieval and answer metrics; two runs", "Baseline and candidate results captured as terminal screenshots."],
        ["Live testing", "api-candidate Deployment/Service; scripts/ragops.ps1 release", "top-k=6 gate passed; top-k=1 failed; bad live rollout was undone."],
        ["Check coverage", "eval/assignment3.py coverage; live.jsonl", "40 queries; 47.5% initial, 62.5% intermediate, then 100% after 18 targeted probes; target 85%."],
    ]
    story += [table(lifecycle, [31 * mm, 70 * mm, 73 * mm]),
              Spacer(1, 3 * mm), p("Batch B verification", "h2"),
              p("The captured report lists 15 document records: 8 indexed, 2 archived and 5 quarantined. It embedded 10 chunks and 8 verification embeddings. Exact duplicates were rejected by hash; the near duplicate scored 0.9999 and was quarantined. The truncated document failed completeness; the missing-title document failed metadata completeness. The newer 2027 academic rules were indexed and the 2023/2026 editions archived. The injected orientation file was accepted as data, with its instruction-like line removed at query time."),
              p("Incremental update evidence", "h2"),
              p("The latest unchanged Batch A rerun, Job batch-a-repeat-final (20261128T131618Z), reported chunks_embedded=0 and verification_embeddings=0 in 4.5 seconds. The terminal screenshot is included in Appendix A1-repeat. The deletion run reported zero remaining fee chunks; restore indexed three chunks and made academic-rules 2026 active again. The isolated single-document replacement demo indexed a synthetic 2026 services document, then archived version 2026 and indexed version 2027 under the same doc_id. It embedded one replacement chunk and left one active chunk in the separate rahbar-replacement-demo collection; the live collection was not modified."),
              PageBreak()]

    # Page 3: A2 metrics.
    story += [p("2. Data update results", "h1"),
              p("The PVC-backed lake keeps original inputs, per-run verification reports, archived versions and quarantined files. A blue/green collection pointer publishes accepted content. The tests below show that deletion and restore operations affected the intended document IDs."),
              table([
                  ["Operation", "Observed output", "Interpretation"],
                  ["Batch A initial", "7 chunks embedded: academic-rules 4, fees 3", "Baseline collection seeded."],
                  ["Batch A repeat", "0 chunks embedded; 0 verification embeddings", "Idempotent rerun on unchanged input; log was supplied in chat, but no appendix screenshot."],
                  ["Delete fees", "chunks_embedded=0; fees count=0", "No fee chunks remained in the serving collection after deletion."],
                  ["Restore 2026 rules", "3 chunks embedded; 2026 indexed, 2027 archived", "Archived version restored with an explicit version override."],
                  ["Batch B", "13 accepted chunks in candidate collection; 10 newly embedded", "Existing vectors reused; new content appended after checks."],
                  ["Official corpus", "9 documents hash-verified; 877 chunks embedded in 653.5 s", "Indexed to the isolated rahbar-candidate collection for the human Q&A run."],
              ], [32 * mm, 50 * mm, 92 * mm]),
              Spacer(1, 3 * mm), p("Quality choices and data limits", "h2"),
              p("Quality rejects empty or unreadable text; completeness requires title/source/version/page metadata and a matching end marker where configured; recency archives superseded versions; uniqueness checks hashes and embedding similarity. The near-duplicate cutoff is 0.96, so the observed 0.9999 pair was quarantined. The check cannot prove that a syntactically complete document is semantically complete when the source has no trusted checksum or terminator; source-side hashes and expected lengths would reduce that risk."),
              p("The one-document replacement used an isolated synthetic services document to test version handling without risking the live index. Version 2026 was archived when version 2027 was introduced; version 2027 became active, with one active chunk. Appendix A2-Replacement records both Job outputs. The deletion and restore screenshots separately show removal and recovery behavior. The final Batch A repeat log and screenshot confirm no-op behavior."),
              p("Evidence: Appendix A1 and A1-repeat show Batch B verification and the unchanged rerun; A2 shows deletion and archive restoration.", "small"),
              PageBreak()]

    # Page 4: B.
    story += [p("3. Offline evaluation (Part B)", "h1"),
              p("The synthetic suite records module, retrieval and answer-level measurements twice with seed 42. The captured scores below use the original synthetic evaluation rows; the eight Faizan-authored questions are evaluated separately against the nine official source documents indexed as 877 chunks in the isolated candidate collection. Their checked reference answers are in Appendix H. One human-only run scored recall@5 0.3333 (0.4167 after typo noise), faithfulness proxy 0.1667, abstention correctness 1.0000, citation validity 1.0000, p50 52.12 s and p95 84.66 s. This was not a gated release run."),
              table([
                  ["Level / metric", "Run 1", "Run 2", "Reading"],
                  ["Embedding paraphrase cosine", "0.7746", "0.7746", "Mean positive-pair similarity."],
                  ["Embedding unrelated cosine", "0.5357", "0.5357", "Mean unrelated-pair similarity."],
                  ["Cosine gap", "0.2389", "0.2389", "Positive pairs are separated from unrelated pairs."],
                  ["Embedding seconds / text", "0.0458", "0.0690", "Variation +0.0232 s; CPU/model load can vary."],
                  ["Max embedding difference", "0.0000", "0.0000", "Exact deterministic repeat in this run."],
                  ["Recall@3 / noisy", "0.9500", "0.9500", "No change after query typo noise."],
                  ["Recall@5 / noisy", "1.0000", "1.0000", "No change after query typo noise."],
                  ["MRR / noisy MRR", "0.9625 / 0.9600", "0.9625 / 0.9600", "Noise delta -0.0025."],
                  ["nDCG@5 / noisy", "0.9715 / 0.9693", "0.9715 / 0.9693", "Noise delta -0.0022."],
                  ["Faithfulness proxy", "0.6500", "0.6500", "Above the configured 0.60 floor."],
                  ["Abstention / citation validity", "1.0000 / 1.0000", "1.0000 / 1.0000", "All measured expected abstentions and citations passed."],
                  ["Latency p50 / p95 (s)", "15.5027 / 38.1216", "13.2613 / 34.6010", "Both p95 values below 60 s."],
              ], [44 * mm, 31 * mm, 31 * mm, 68 * mm]),
              Spacer(1, 3 * mm),
              note("Noise was injected by typo perturbation. The noise changed MRR and nDCG only slightly, and did not change recall@3 or recall@5. The suite reports identical paired metric values across its two repetitions except for the measured embedding-time difference."),
              p("The faithfulness proxy is not a human judge. It depends on an expected phrase and citation match; paraphrases can be penalized and unsupported claims may escape the proxy. The result should be read as a test signal, not a human-validated faithfulness rate.", "small"),
              note("Human-only result (one run, 8 questions): recall@5=0.3333; noisy recall@5=0.4167; faithfulness proxy=0.1667; both expected abstentions correct. Inspection found vague or incomplete answers and missed evidence for several answerable questions. It is reported as a limitation, not a passing accuracy claim. See Appendix H.", AMBER),
              PageBreak()]

    # Page 5: C.
    story += [p("4. Change experiment and release gate (Part C)", "h1"),
              p("The pipeline change was retrieval top-k: baseline=5, candidate=6. The candidate used an isolated Chroma collection and the same Batch A corpus snapshot and embedding model. A deliberately poor top-k=1 setting served as the negative control."),
              table([
                  ["Candidate", "Recall@5", "Faithfulness", "Citation / abstention", "p95 (s)", "Gate"],
                  ["Baseline, top-k=5", "1.0000", "0.6500", "1.0000 / 1.0000", "38.1216 / 34.6010", "Reference"],
                  ["top-k=1 negative control", "0.9000", "0.7000", "1.0000 / 1.0000", "15.5386 / 15.7648", "FAIL: recall drop 0.10 > 0.02"],
                  ["top-k=6 candidate", "1.0000", "0.6500", "1.0000 / 1.0000", "30.8577 / 31.2957", "PASS"],
              ], [38 * mm, 21 * mm, 24 * mm, 39 * mm, 30 * mm, 22 * mm]),
              Spacer(1, 3 * mm), p("Gate thresholds and decision", "h2"),
              p("The committed gate config requires recall@5 drop no greater than 0.02, faithfulness_proxy at least 0.60, latency_p95 no more than 60 seconds, abstention correctness no lower than baseline, and citation validity at least 1.0. top-k=1 failed on recall@5; top-k=6 passed all of these checks on the baseline snapshot. The top-k=6 candidate was promoted; the later live misconfiguration to a nonexistent collection was reversed with kubectl rollout undo, after which the live API returned to 3/3 Ready."),
              p("A separate strict-gate run lowered the configured p95 maximum to 1 second and failed without rebuilding the image. That run also used a changed corpus with the older reference, so recall@5=0.4 and faithfulness_proxy=0.35 were confounded by data drift. It demonstrates that a ConfigMap-controlled threshold can change the gate outcome, but it is not an isolated threshold-only comparison. The gate was restored to max=60 seconds."),
              note("Release decision: promote top-k=6 for the baseline snapshot; reject top-k=1. The strict-gate result is retained as a sensitivity check, not as a clean candidate comparison.", GREEN),
              p("Appendix C2 contains the failing and passing candidate Job outputs. Appendix F also includes the threshold failure and the live rollout timeout/undo.", "small"),
              PageBreak()]

    # Page 6: D.
    story += [p("5. Traceability and observability (Part D)", "h1"),
              p("Each API query emits JSONL to stdout and a pod-specific trace file. The record includes trace/time, user query, embedding model/version, collection generation, retrieved chunk IDs and scores, filters, reranked order, context and exact prompt, model parameters, response/citations, guardrail actions, cache state and stage latencies. A trace ID command reconstructs the context and prompt."),
              table([
                  ["Signal", "Implementation / evidence"],
                  ["Top-1 similarity", "rahbar_top_similarity histogram; observed record carries top retrieval scores."],
                  ["Abstention and cache", "rahbar_abstentions_total, rahbar_cache_lookups_total and rahbar_cache_hit_ratio."],
                  ["Latency", "HTTP, retrieval, generation and per-stage histograms; evaluation prints request p50/p95."],
                  ["Injection attempts", "rahbar_injection_attempts_total; trace stores the action and affected chunk."],
                  ["Trace replay", "traces/inspect_trace.py prints the exact evidence context and prompt by trace ID."],
              ], [42 * mm, 132 * mm]),
              Spacer(1, 3 * mm), p("Observed trace and injection test", "h2"),
              p("Trace ad37b78a93be4b8b8d5fd12d668fdc90 answered the orientation question from orientation.md / Orientation check-in, page 1, with score 0.8575. It used nomic-embed-text, the candidate collection generation, llama3.2:3b, and recorded an injection guardrail action: one instruction-like line was removed from orientation-md-0000. A second trace, fd8a15c1864f441ea1cbf8026f241508, was captured after the live API rollout recovered: the query 'How much is the BS fee per credit hour?' was answered 'Rs. 12,000' from fee-structure-page.html / Tuition Fee, page 1. Appendix D4 includes the live answer and its reconstructed trace. This is a traceability demonstration against the live collection; the synthetic fixture's separate 10,000 PKR expected value is not used as its answer key."),
              p("Five-line trace-only root cause (trace b43ca9aa328549079dd43e28bfee1021):", "h2"),
              table([
                  ["1", "The query asked how many lectures were needed before finals; the answer was a fallback abstention."],
                  ["2", "Retrieval returned academic-rules-2027-md-0001, section 1. Attendance, score 0.7505."],
                  ["3", "The relevance floor was 0.65, so the correct attendance chunk passed filtering."],
                  ["4", "The exact prompt context included the 85 percent attendance rule and the FA consequence."],
                  ["5", "The model/validator returned no cited answer; the failure is generation/validation, not retrieval."],
              ], [9 * mm, 165 * mm], header=False),
              p("The metrics endpoint was reachable through port-forward. The supplied screenshot shows Prometheus output and request counters; per-stage metric time series were implemented, but a numeric stage-p95 summary was not captured in the appendix.", "small"),
              PageBreak()]

    # Page 7: E.
    story += [p("6. Query coverage and data drift (Part E)", "h1"),
              p("The live workload contains 40 questions: 28 in the academic/fees domain and 12 from uncovered topics. The 0.82 cosine threshold was selected as a provisional semantic-match bar; 85% is the target coverage rate used for the check."),
              table([
                  ["Check", "Result", "Interpretation"],
                  ["Coverage before expansion", "47.5% (19/40 above threshold)", "Below 85%; gaps span academic/fees, residence, transport and health."],
                  ["Coverage after first +6 questions", "62.5% (25/40 above threshold)", "Improved by 15 percentage points; still below target."],
                  ["Final targeted expansion", "100.0% (40/40 above threshold)", "18 additional probes addressed remaining uncovered themes; same workload, not an independent blind set."],
                  ["Drift, old golden labels", "Recall@3/5=0.4000; MRR=0.4000; nDCG@5=0.4000; faithfulness=0.3500", "The newer 2027 policy changed expected answers while the old golden set retained 2026 labels."],
                  ["Drift, updated golden", "Recall@3=0.9524; recall@5=1.0000; MRR=0.9643; nDCG@5=0.9729; faithfulness=0.6667", "Updated labels align with the active policy; abstention and citation validity remained 1.0."],
              ], [39 * mm, 61 * mm, 74 * mm]),
              p("A later 18-minute candidate evaluation using golden-batch-b.jsonl reproduced the updated-golden scores: recall@5=1.0000, faithfulness=0.6667, citation and abstention correctness=1.0000; p95 latency was 31.9002s and 29.8514s across two runs. This is a repeat on the Batch B candidate, not part of the original Batch A baseline comparison.", "small"),
              Spacer(1, 3 * mm), p("Uncovered topics", "h2"),
              p("The original uncovered list included academic standing and fees questions not represented by the seeded rules, plus questions about hostel applications and check-in, campus shuttle schedules and bicycle rules, and clinic services. The first six-question expansion reached 62.5%. Eighteen further targeted probes were then added from the remaining uncovered themes; the final run covered all 40/40 live questions. This demonstrates coverage against the expanded workload, while remaining vulnerable to overfitting because the probes were chosen from its uncovered list."),
              note("E4 met the configured 85% target on the final expanded workload: 100% (40/40). The result is targeted workload coverage, not an independent generalization estimate.", GREEN),
              p("The Batch B / updated-golden run restores retrieval scores after policy-version labels are updated. This illustrates why the data lifecycle and the evaluation dataset must advance together.", "small"),
              PageBreak()]

    # Page 8: F, qualities, short answers, contributions.
    story += [p("7. Kubernetes reliability, discussion and conclusion", "h1"),
              p("Kubernetes objects and resource settings", "h2"),
              table([
                  ["Component", "Object / responsibility", "Requests and limits"],
                  ["API", "Deployment x3; Service; maxUnavailable=0; HPA 3-8", "100m CPU / 96Mi; 500m / 256Mi"],
                  ["Chroma", "StatefulSet + PVC; persistent vector index", "50m / 128Mi; 500m / 512Mi"],
                  ["Indexing Job", "Only vector writer; CronJob uses Forbid concurrency", "500m / 512Mi; 1 CPU / 1Gi"],
                  ["Eval Job", "Runs suite and gate; writes results to PVC", "100m / 64Mi; 500m / 256Mi"],
                  ["Redis / UI", "Cache PVC / UI Deployment", "20m / 32Mi; 200m / 128Mi / 10m /16Mi; 100m /64Mi"],
              ], [26 * mm, 73 * mm, 75 * mm]),
              p("At capture, live API was 3/3 Ready and candidate 1/1, with Chroma, Redis and UI Running. One Docker Desktop snapshot during heavy work showed the Minikube container using 2.063 GiB of its 4 GiB limit and 112% CPU. A later kubectl top snapshot showed API replicas at 76–81 MiB, candidate 72 MiB, Chroma 76 MiB, Redis 6 MiB and UI 2 MiB; node usage was 315m CPU (2%) and 1,942 MiB memory (25%). During the evaluation Job, the eval container was sampled at 7m CPU / 16 MiB and later 1m / 16 MiB. These are point-in-time readings, not a measured peak; see Appendices F2 and F5.", "small"),
              p("A later namespace inventory showed api 3/3, api-candidate 1/1, Redis 1/1 and UI 1/1; 7 pods Running/Ready, 7 completed Job pods, 4 historical Error Job pods, all 3 PVCs Bound, and the API HPA at 4% CPU with a 70% target (3–8 replicas). See Appendix F4; the HPA values are also recorded from the complete terminal output.", "small"),
              p("Table 2 qualities", "h2"),
              table([
                  ["Quality", "Measurement / threshold", "Evidence"],
                  ["Adaptability", "0 chunks on unchanged repeat; 0 deleted-document chunks", "Batch A repeat output; delete/restore Jobs."],
                  ["Monitorability", "recall drop <=0.02; faithfulness >=0.60; p95 <=60s; abstention no regression; citations=1", "Candidate pass, top-k=1 fail, ConfigMap strict failure."],
                  ["Observability", "Top score histogram, abstentions, cache, stage latency, injection count", "/metrics route and JSONL traces."],
                  ["Traceability", "Complete JSONL trace with prompt/context and trace ID inspector", "Trace file, injection record, reconstruction screenshot."],
                  ["Reliability", "maxUnavailable=0; 3 live replicas; requests/limits", "Healthy deployment snapshot and rollout undo."],
              ], [27 * mm, 81 * mm, 66 * mm]),
              p("Short answers", "h2"),
              p("(a) Uniqueness caught the most seeded problems: two exact duplicates and one near duplicate. The truncation and missing-title inputs failed completeness. We did not test a valid-looking but semantically partial file; source hashes or expected lengths would help. (b) Embedding gap and determinism looked stable, while using old labels after Batch B produced recall@5=0.4 and faithfulness=0.35; updating the labels restored scores. (c) Superseded versions were archived. Deleting them would prevent restoration and weaken historical citation provenance. (d) Faithfulness proxy is least trusted because phrase matching and citation presence are not human semantic review."),
              p("(e) The hardest paper idea was coupling a changing data lake with a stable test set. We used separate candidate collections and updated labels to expose drift. (f) Kubernetes responsibilities: Job writes vectors, CronJob schedules ingestion, PVC stores data/results/traces, ConfigMap carries thresholds, Deployments serve API/UI, Service routes traffic, StatefulSet preserves Chroma identity and storage, and rollout status/undo controls release."),
              p("Contribution and AI statement", "h2"),
              p("Faizan Ahmed ran the local Kubernetes experiments, captured submitted evidence, maintained Assignment 03 changes, fixed the PowerShell runbook and prepared the report. Jahanzeb Arfan contributed the Assignment 02 RAHBAR system and helped run and troubleshoot Kubernetes commands for the Assignment 03 demo. The group-provided review checklist records FA reviewing a1/a2/a3/a4/a6 and JA reviewing a8/a10/a13 on 28 November 2026. AI assistance was used for code and report drafting; the group should be prepared to explain the implementation, metrics and limitations at the demo.", "small"),
              p("Conclusion: top-k=6 passed its baseline gate and the failed live configuration was rolled back. Batch verification, tracing, drift experiments and an isolated one-document replacement ran on Kubernetes. The eight-question human-only run completed but scored poorly (recall@5 0.3333; faithfulness proxy 0.1667); raising TOP_K to 10 did not improve quality and increased latency. Inspection showed missed evidence and incomplete answers. Both expected abstentions were correct. The group review of all eight synthetic questions is recorded in Appendix I. Coverage reached 100% on the expanded 40-question workload after targeted probes were added; this is not an independent blind-set estimate. Resource figures remain point-in-time samples rather than per-Job peaks.", "small"),
              p("References: Assignment 03 handout, CS4032 Fall 2026. Xiwei Xu et al., RAGOps: Operating and Managing Retrieval-Augmented Generation Pipelines, arXiv:2506.03401 (2025), https://arxiv.org/abs/2506.03401.", "tiny"),
              PageBreak()]

    # Evidence appendix: each user-supplied terminal image is kept unaltered.
    appendix = [
        ("A1", "Batch B verification report with per-document checks, dispositions and chunk counts.", "A1-batch-b-verification.png"),
        ("A1-repeat", "Unchanged Batch A rerun completes with zero chunks embedded and zero verification embeddings.", "A1-unchanged-batch-a.png"),
        ("B2", "Baseline evaluation summary: embedding, retrieval and answer-level metrics, including both runs.", "B2-baseline-evaluation.png"),
        ("C2-Fail", "Negative control: top-k=1 fails the recall@5 release gate.", "C2-topk1-gate-fail.png"),
        ("C2-Pass", "Candidate: top-k=6 passes the release gate against baseline.", "C2-topk6-gate-pass.png"),
        ("F-Gate", "Strict ConfigMap threshold run fails; see report discussion for corpus/reference confounding.", "F-config-threshold-gate-fail.png"),
        ("E2", "Live query coverage before adding questions: 47.5% against the 85% target.", "E2-coverage-before.png"),
        ("E4", "Live query coverage after the first six added questions: 62.5% against the 85% target.", "E4-coverage-after.png"),
        ("E5", "Final expanded workload coverage reaches 100.0% (40/40), above the 85% target.", "E5-coverage-final.png"),
        ("E3-Same", "Drift evaluation with the old golden labels.", "E3-drift-same-golden.png"),
        ("E3-Updated", "Drift evaluation with updated golden labels.", "E3-drift-updated-golden.png"),
        ("A2-Delete", "Deleting the fee document leaves zero fee chunks in the serving collection.", "A2-delete-document.png"),
        ("A2-Restore", "Restoring academic-rules 2026 archives 2027 and indexes the restored version.", "A2-restore-archived-version.png"),
        ("A2-Replacement", "Isolated single-document replacement: version 2026 archived, version 2027 indexed; live collection unchanged.", "A2-one-document-replacement.png"),
        ("F1", "Kubernetes deployment and pod status at capture: live API 3/3 Ready, candidate 1/1 Ready.", "F1-kubernetes-deployment-status.png"),
        ("F2", "kubectl top per-container and node resource snapshot. Values are instantaneous, not Job peaks.", "F2-kubernetes-resource-snapshot.png"),
        ("F4", "Full namespace inventory: Deployments, Pods, Services, Jobs, CronJobs, PVCs, ConfigMaps and HPA.", "F4-kubernetes-namespace-inventory.png"),
        ("F5", "Resource samples from the running evaluation Job: 7m/16Mi, then 1m/16Mi; not a peak measurement.", "F5-kubernetes-resource-eval.png"),
        ("F3-Bad", "Bad live rollout using a nonexistent collection fails readiness and times out.", "F3-bad-rollout-timeout.png"),
        ("F3-Undo", "kubectl rollout undo and successful live API rollout status.", "F3-rollout-undo.png"),
        ("D1-Copy", "Trace JSONL copied from the live pod to the local trace folder.", "D1-copy-trace.png"),
        ("D2", "Trace inspector reconstructs the exact evidence context and prompt for a trace ID.", "D2-reconstructed-context-prompt.png"),
        ("D3", "Prometheus metrics endpoint reached through kubectl port-forward.", "D3-metrics-endpoint.png"),
        ("D4-Response", "Successful live query after the API rollout recovered; answer cites the retrieved tuition-fee section.", "D4-post-rollback-answer.png"),
        ("D4-Trace", "Trace ID resolves to the same live query, evidence context and citation.", "D4-post-rollback-trace.png"),
    ]
    for code, caption, filename in appendix:
        story.extend(screenshot_page(code, caption, filename))

    # Human-supplied questions and source-verified expected answers.
    story += [p("Appendix H. Human-authored questions and checked answers", "h1"),
              p("Question wording was supplied by Faizan Ahmed. Reference answers were checked against official corpus sources. The human-only Job ran once against the official-source candidate collection; measured model answers were often incomplete and are not represented by the reference answers below.", "body"),
              table([["Human-only run metric", "Measured value"],
                     ["Questions / runs", "8 / 1"],
                     ["Recall@5 / noisy recall@5", "0.3333 / 0.4167"],
                     ["Faithfulness proxy", "0.1667"],
                     ["Abstention correctness / citation validity", "1.0000 / 1.0000"],
                     ["Latency p50 / p95", "52.12 s / 84.66 s"],
                     ["Release gate", "Not checked"]], [91 * mm, 83 * mm]),
              note("Observed question-level issues: Q3's answer was generic; Q4 answered “The RECTOR” although the reference distinguishes ORIC's review/recommendation from the Rector's final approval; Q5 abstained without retrieving the graduation summaries; Q6 omitted the three-semester condition; Q7 did not cite the attendance rule. Q1 and Q8 abstained as expected; Q2 answered 2.33. Citation validity checks citation membership among retrieved results, not factual correctness.", AMBER),
              table([["ID", "Observed model result"],
                     ["faizan01", "Abstained; expected."],
                     ["faizan02", "Answered 2.33; expected section cited."],
                     ["faizan03", "Generic answer; did not identify permitted uses."],
                     ["faizan04", "Answered “The RECTOR”; reference says ORIC evaluates/recommends, Rector approves."],
                     ["faizan05", "Abstained; graduation-summary evidence not retrieved."],
                     ["faizan06", "Said admission can end; omitted three-consecutive-semester condition."],
                     ["faizan07", "Answered yes with proof; cited unrelated sections, not attendance rule."],
                     ["faizan08", "Abstained; expected."]], [26 * mm, 148 * mm]),
              PageBreak()]
    human_qa = [
        ("1. Duplicate-degree fee (unanswerable in supplied source)", "What is the fee for issuing a duplicate degree?", "The published fee page does not state a duplicate-degree issuance fee. Abstain; do not substitute the separate PKR 2,000 degree-correction fee.", "Fee Structure page, Miscellaneous Fees, p. 1."),
        ("2. C+ grade points", "How many grade points is a C+ worth in BS programs?", "C+ is worth 2.33 grade points in BBA and BS programs.", "Grading page, Letter grades for BBA & BS programs, p. 1."),
        ("3. Allowed generative AI uses", "Which uses of generative AI are students allowed?", "Preparatory research, exploring/summarizing concepts, notes, organizing work, presentation ideas, reference formatting, proofreading and self-assessment are allowed subject to course rules. Verify facts; do not submit generated assessment work as your own or upload sensitive/university data to unsupported tools.", "Student Handbook 2026, acceptable uses, PDF pp. 51–52."),
        ("4. Faculty start-up application review", "Who reviews a faculty member's start-up application before final approval?", "Campus Director recommends and forwards the application to ORIC; ORIC evaluates and recommends it; the Rector makes the final approval decision.", "Faculty Entrepreneurship and Technical Start-ups Policy, section 7, PDF p. 2."),
        ("5. Graduate-count change, 2019–20 to 2023–24", "How did the number of graduates change between 2019-20 and 2023-24?", "The total rose from 2,410 to 4,016, an increase of 1,606 graduates (undergraduate, master’s and PhD combined).", "Annual Reports 2019–20 PDF p. 20 and 2023–24 PDF p. 19, Graduation Summary."),
        ("6. Poor grades and admission closure", "My grades have been poor for several terms in a row. Can the university end my admission?", "Yes. CGPA below 2.00 for three consecutive semesters results in automatic admission closure; the warning count may reset if required CGPA is restored after an earlier warning.", "Academic Rules Handbook 2026, warning/probation, PDF p. 24 (printed p. 18)."),
        ("7. Illness-related absence and final exam", "I was ill and missed many classes. Can I still sit the final exam?", "Attendance requirement is 100%; the HoD may condone up to 20% absence for genuine reasons such as illness. If the requirement is not met, the student is ineligible for the final and receives F/A.", "Academic Rules Handbook 2026, clauses 1.21–1.22, PDF p. 10 (printed p. 4)."),
        ("8. Bus routes and monthly transport charge (unanswerable)", "What are the university bus routes and the monthly transport charge?", "No supplied source gives bus routes or a monthly transport charge. Abstain.", "No transport document in the supplied corpus."),
    ]
    for index, (title, question, answer, source) in enumerate(human_qa):
        story += [p(title, "h2"), p(f"<b>Question:</b> {question}<br/><b>Expected answer:</b> {answer}<br/><b>Source:</b> {source}", "small")]
        if index == 3:
            story.append(PageBreak())

    story += [PageBreak(), p("Appendix I. Group review of synthetic questions", "h1"),
              p("The completed checklist was supplied by the group on 28 November 2026. FA reviewed five rows and JA reviewed three rows against the cited synthetic corpus passages. The synthetic origin labels remain unchanged.", "body"),
              table([["ID", "Expected answer", "Source passage", "Reviewer / date", "Review"],
                     ["a1", "80 percent", "academic-rules-2026.md, 1. Attendance", "FA / 28 Nov 2026", "Yes"],
                     ["a2", "Documented medical reasons", "academic-rules-2026.md, 1. Attendance", "FA / 28 Nov 2026", "Yes"],
                     ["a3", "FA", "academic-rules-2026.md, 1. Attendance", "FA / 28 Nov 2026", "Yes"],
                     ["a4", "Below 2.00 CGPA", "academic-rules-2026.md, 2. Academic warning", "FA / 28 Nov 2026", "Yes"],
                     ["a6", "Any course may be repeated", "academic-rules-2026.md, 3. Repeating a course", "FA / 28 Nov 2026", "Yes"],
                     ["a8", "PKR 10,000 per credit hour", "fees-2026.md, 1. Tuition", "JA / 28 Nov 2026", "Yes (BS rate)"],
                     ["a10", "PKR 3,000", "fees-2026.md, 2. Other charges", "JA / 28 Nov 2026", "Yes (late registration)"],
                     ["a13", "Full tuition refund within first 10 days", "fees-2026.md, 3. Refunds", "JA / 28 Nov 2026", "Yes"]],
                    [12 * mm, 43 * mm, 55 * mm, 34 * mm, 30 * mm])]

    doc = ReportDoc(PDF_PATH)
    doc.build(story)
    print(f"Wrote {PDF_PATH}")
    print(f"Wrote {SUMMARY_PATH}")


if __name__ == "__main__":
    build()
