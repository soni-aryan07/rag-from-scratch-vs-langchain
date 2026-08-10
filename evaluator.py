import gradio as gr
import pandas as pd
from collections import defaultdict
from dotenv import load_dotenv

from evaluation.evals import evaluate_all_retrievals, evaluate_all_answers

load_dotenv(override=True)

# Thresholds for color coding
RETRIEVAL_GREEN = 0.9
RETRIEVAL_AMBER = 0.75
COVERAGE_GREEN = 90.0
COVERAGE_AMBER = 75.0
ANSWER_GREEN = 4.5
ANSWER_AMBER = 4.0


def get_color(value: float, green: float, amber: float) -> str:
    """Return green/orange/red depending on where value falls vs thresholds."""
    if value >= green:
        return "green"
    elif value >= amber:
        return "orange"
    return "red"


def metric_card(label: str, value: float, green: float, amber: float, suffix: str = "") -> str:
    """Build one colored HTML metric card."""
    color = get_color(value, green, amber)
    return f"""
    <div style="margin: 10px 0; padding: 15px; background-color: #f5f5f5;
                border-radius: 8px; border-left: 5px solid {color};">
        <div style="font-size: 14px; color: #666; margin-bottom: 5px;">{label}</div>
        <div style="font-size: 28px; font-weight: bold; color: {color};">{value:.2f}{suffix}</div>
    </div>
    """


def completion_banner(count: int) -> str:
    return f"""
    <div style="margin-top: 20px; padding: 10px; background-color: #d4edda;
                border-radius: 5px; text-align: center; border: 1px solid #c3e6cb;">
        <span style="font-size: 14px; color: #155724; font-weight: bold;">
            ✓ Evaluation Complete: {count} tests
        </span>
    </div>
    """


def run_retrieval_evaluation(progress=gr.Progress()):
    total_mrr = total_ndcg = total_coverage = 0.0
    category_scores = defaultdict(list)
    count = 0

    for test, result, prog in evaluate_all_retrievals():
        count += 1
        total_mrr += result.mrr
        total_ndcg += result.ndcg
        total_coverage += result.keywords_coverage
        category_scores[test.category].append(result.mrr)
        progress(prog, desc=f"Evaluating test {count}...")

    avg_mrr = total_mrr / count
    avg_ndcg = total_ndcg / count
    avg_coverage = total_coverage / count

    html = "<div>"
    html += metric_card("Mean Reciprocal Rank (MRR)", avg_mrr, RETRIEVAL_GREEN, RETRIEVAL_AMBER)
    html += metric_card("Normalized DCG (nDCG)", avg_ndcg, RETRIEVAL_GREEN, RETRIEVAL_AMBER)
    html += metric_card("Keyword Coverage", avg_coverage, COVERAGE_GREEN, COVERAGE_AMBER, suffix="%")
    html += completion_banner(count)
    html += "</div>"

    df = pd.DataFrame(
        [
            {"Category": cat, "Average MRR": sum(v) / len(v), "Metric": "MRR"}
            for cat, v in category_scores.items()
        ]
    )

    return html, df


def run_answer_evaluation(progress=gr.Progress()):
    total_accuracy = total_completeness = total_relevance = 0.0
    category_scores = defaultdict(list)
    count = 0

    for test, result, prog in evaluate_all_answers():
        count += 1
        total_accuracy += result.accuracy
        total_completeness += result.completeness
        total_relevance += result.relevance
        category_scores[test.category].append(result.accuracy)
        progress(prog, desc=f"Evaluating test {count}...")

    avg_accuracy = total_accuracy / count
    avg_completeness = total_completeness / count
    avg_relevance = total_relevance / count

    html = "<div>"
    html += metric_card("Accuracy", avg_accuracy, ANSWER_GREEN, ANSWER_AMBER, suffix="/5")
    html += metric_card("Completeness", avg_completeness, ANSWER_GREEN, ANSWER_AMBER, suffix="/5")
    html += metric_card("Relevance", avg_relevance, ANSWER_GREEN, ANSWER_AMBER, suffix="/5")
    html += completion_banner(count)
    html += "</div>"

    df = pd.DataFrame(
        [
            {"Category": cat, "Average Accuracy": sum(v) / len(v), "Metric": "Accuracy"}
            for cat, v in category_scores.items()
        ]
    )

    return html, df


def main():
    theme = gr.themes.Soft(primary_hue="purple", secondary_hue="purple")

    with gr.Blocks(title="RAG Evaluation Dashboard", theme=theme) as app:
        gr.Markdown("# RAG Evaluation Dashboard")

        with gr.Tabs():
            with gr.Tab("🔍 Retrieval Evaluation"):
                retrieval_button = gr.Button("Run Evaluation", variant="primary", size="lg")
                with gr.Row():
                    retrieval_html = gr.HTML("<div style='padding:20px;text-align:center;color:#999;'>Click 'Run Evaluation' to start</div>")
                    retrieval_chart = gr.BarPlot(
                        x="Category", y="Average MRR", color="Metric",
                        title="Average MRR by Category",
                        y_lim=[0, 1], height=400,
                        color_map={"MRR": "#8e44ad"},
                    )

            with gr.Tab("💬 Answer Evaluation"):
                answer_button = gr.Button("Run Evaluation", variant="primary", size="lg")
                with gr.Row():
                    answer_html = gr.HTML("<div style='padding:20px;text-align:center;color:#999;'>Click 'Run Evaluation' to start</div>")
                    answer_chart = gr.BarPlot(
                        x="Category", y="Average Accuracy", color="Metric",
                        title="Average Accuracy by Category",
                        y_lim=[1, 5], height=400,
                        color_map={"Accuracy": "#8e44ad"},
                    )

        retrieval_button.click(fn=run_retrieval_evaluation, outputs=[retrieval_html, retrieval_chart])
        answer_button.click(fn=run_answer_evaluation, outputs=[answer_html, answer_chart])

    app.launch(inbrowser=True)


if __name__ == "__main__":
    main()