import argparse
import json
import yaml
from src.orchestrator.planner import PlannerAgent
from src.agents.data_agent import DataAgent
from src.agents.insight_agent import InsightAgent
from src.agents.evaluator_agent import EvaluatorAgent
from src.agents.creative_agent import CreativeAgent
from src.utils.logger import log_event


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("query", type=str, help="User question, e.g., 'Analyze ROAS drop'")
    args = parser.parse_args()

    # Load config
    with open("config/config.yaml", "r") as f:
        config = yaml.safe_load(f)

    log_event("system_start", {"query": args.query})

    # Initialize agents
    planner = PlannerAgent()
    data_agent = DataAgent(config["data_path"])
    insight_agent = InsightAgent()
    evaluator = EvaluatorAgent()
    creative_agent = CreativeAgent()

    # Step 1 – Planner decomposes tasks
    tasks = planner.plan(args.query)
    log_event("planner_output", {"tasks": tasks})

    # Step 2 – Load dataset summary
    dataset_summary = data_agent.load_and_summarize()
    log_event("data_summary", dataset_summary)

    # Step 3 – Generate hypotheses
    hypotheses = insight_agent.generate_hypotheses(dataset_summary, tasks)
    log_event("hypotheses_generated", hypotheses)

    # Step 4 – Quantitatively evaluate hypotheses
    evaluated = evaluator.evaluate(hypotheses, dataset_summary)
    log_event("evaluated_hypotheses", evaluated)

    # Step 5 – Creative recommendations for low CTR
    creatives = creative_agent.generate_creatives(dataset_summary)
    log_event("creative_output", creatives)

    # Step 6 – Save outputs
    with open("reports/insights.json", "w") as f:
        json.dump(evaluated, f, indent=4)

    with open("reports/creatives.json", "w") as f:
        json.dump(creatives, f, indent=4)

    # Human-readable report
    with open("reports/report.md", "w") as f:
        f.write("# Facebook ROAS Diagnostic Report\n\n")
        f.write("## Insights\n")
        for h in evaluated:
            f.write(f"- **{h['hypothesis']}** — Confidence: {h['confidence']}\n")
            f.write(f"  Evidence: {h['evidence']}\n\n")

        f.write("## Creative Recommendations\n")
        for c in creatives:
            f.write(f"- Campaign: {c['campaign_name']}\n")
            f.write(f"  New Message: {c['new_message']}\n\n")

    print("✅ Analysis complete! Check reports/ folder for results.")


if __name__ == "__main__":
    main()
